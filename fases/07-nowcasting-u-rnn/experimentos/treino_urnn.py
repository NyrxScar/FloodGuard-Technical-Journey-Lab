#!/usr/bin/env python3
"""Harness de treinamento e avaliação do U-RNN (Fase 7, etapa 2026-12).

Por que este arquivo existe
---------------------------
O `main.py` entregue (upstream Cao et al., com adaptações) treina, mas:

* não separa **validação** do **teste**: durante o treino ele avalia o conjunto
  de *teste* a cada 50 épocas, e o "melhor modelo" é escolhido pela perda de
  *treino* da última amostra da época;
* não registra tempo, memória nem curvas em arquivo simples;
* não tem orçamento de tempo, e a retomada depende de nomes de arquivo.

Este harness **reutiliza as funções originais** (`main.model_forward`, que
implementa a janela deslizante SWP, `test.Inference` e `test.compute_metrics`)
e acrescenta somente a "casca" experimental:

* divisão explícita treino / validação / teste (o teste só é usado no fim);
* checkpoints `last.pth.tar` (retomada) e `best.pth.tar` (melhor validação);
* orçamento de tempo (`--max-minutes`) e parada limpa por SIGINT/SIGTERM,
  sempre registrando o motivo em `status.json`;
* `history.csv` por época (perdas, métricas de validação, tempo, memória);
* seleção de dispositivo `auto | cpu | cuda | mps`;
* `--modo duas-cabecas` (padrão): corrige um defeito do upstream descrito
  abaixo. `--modo original` reproduz o comportamento entregue.

Defeito do upstream corrigido aqui (sem alterar o código entregue)
------------------------------------------------------------------
A cabeça `YOLOXHead` calcula profundidade e probabilidade de célula molhada e
zera a profundidade onde a probabilidade < 0,5 (máscara rígida, sem gradiente).
`ED.forward` devolve só a profundidade, e `main.accumulate_predictions` monta a
"previsão de classe" da perda como `profundidade >= 0,5` (inteiros 0/1). Assim
o ramo de classificação NUNCA recebe gradiente, a Focal BCE vira uma constante
(log 1e-9) e, se a máscara fechar a grade inteira, a regressão também para de
receber gradiente: o treino "morre" (observado no experimento 02).
No modo `duas-cabecas`, durante o TREINO: a Focal BCE usa a probabilidade real
do ramo de classificação e a máscara não é aplicada à profundidade. Na
AVALIAÇÃO nada muda: o `test.Inference` original, com máscara, é usado.

Exemplos (a partir desta pasta)
--------------------------------
    # 1) teste de fumaça: 1 época, 1 evento de treino, sem validação
    python treino_urnn.py --run smoke --epochs 1 --train-limit 1 --eval-every 0

    # 2) treino reduzido com validação a cada 5 épocas e limite de 2 h
    python treino_urnn.py --run reduzido --epochs 50 --eval-every 5 --max-minutes 120

    # 3) retomar o mesmo experimento de onde parou
    python treino_urnn.py --run reduzido --epochs 50 --eval-every 5 --resume

    # 4) avaliação final no TESTE com o melhor checkpoint
    python treino_urnn.py --run reduzido --final-test

    # 5) avaliar os pesos pré-treinados dos autores (sem treinar)
    python treino_urnn.py --run pretreinado --evaluate ../repositorio-entregue/U-RNN/exp/20260316_130418_443889/save_model/checkpoint_143_0.065581453.pth.tar
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import platform
import random
import signal
import sys
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
CODE = (HERE.parent / "repositorio-entregue" / "U-RNN" / "code").resolve()
DEFAULT_DATA = (CODE.parent / "data" / "urbanflood24_lite").resolve()

# O código entregue usa imports relativos à pasta code/ (inclusive um módulo
# chamado `test`, que colidiria com o pacote `test` da biblioteca padrão).
sys.path.insert(0, str(CODE))
os.environ.setdefault("WANDB_MODE", "disabled")

import numpy as np  # noqa: E402
import torch  # noqa: E402

import main as urnn_main  # noqa: E402  (funções originais de treino)
import test as urnn_test  # noqa: E402  (inferência e métricas originais)
from src.lib.dataset.Dynamic2DFlood import (  # noqa: E402
    Dynamic2DFlood, MinMaxScaler, r_MinMaxScaler)
from src.lib.model.networks.losses import select_loss_function  # noqa: E402
from src.lib.model.networks.model import ED  # noqa: E402
from src.lib.model.networks.net_params import get_network_params  # noqa: E402
from src.lib.dataset.Dynamic2DFlood import preprocess_inputs  # noqa: E402
from src.lib.utils.general import initialize_states, to_device  # noqa: E402
from src.lib.utils.net_config import get_input_channels, load_net_config  # noqa: E402

# Eventos de treino de location1 (lista oficial `location1_train.txt`).
# Dois são separados para validação: um de menor e um de maior tempo de retorno.
VAL_DEFAULT = ["r100y_p0.7_d3h", "r500y_p0.6_d3h"]

STOP_REQUESTED = {"flag": False, "signal": None}


def _on_signal(signum, _frame):
    STOP_REQUESTED["flag"] = True
    STOP_REQUESTED["signal"] = signal.Signals(signum).name
    print(f"\n[harness] {STOP_REQUESTED['signal']} recebido: "
          "a época atual termina, o checkpoint é salvo e o processo encerra.",
          flush=True)


# ─────────────────────────────── utilidades ────────────────────────────────

def pick_device(name: str) -> torch.device:
    name = name.lower()
    if name == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda:0")
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return torch.device("mps")
        if hasattr(torch, "xpu") and torch.xpu.is_available():
            return torch.device("xpu")
        return torch.device("cpu")
    if name.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit("CUDA pedida, mas torch.cuda.is_available() é False. "
                         "Use --device cpu ou --device auto.")
    return torch.device(name)


def proc_mem_mb() -> dict:
    """RSS atual e pico (VmHWM) do processo, em MB (Linux)."""
    out = {"rss_mb": None, "rss_pico_mb": None}
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                out["rss_mb"] = round(int(line.split()[1]) / 1024, 1)
            elif line.startswith("VmHWM:"):
                out["rss_pico_mb"] = round(int(line.split()[1]) / 1024, 1)
    except OSError:
        pass
    return out


def environment(device: torch.device) -> dict:
    env = {
        "data_hora": dt.datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "so": f"{platform.system()} {platform.release()} {platform.machine()}",
        "dispositivo": str(device),
        "torch_threads": torch.get_num_threads(),
        "cuda_disponivel": torch.cuda.is_available(),
        "cuda_versao_build": torch.version.cuda,
        "xpu_disponivel": bool(hasattr(torch, "xpu") and torch.xpu.is_available()),
        "cpu_logicas": os.cpu_count(),
    }
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                env["cpu_modelo"] = line.split(":", 1)[1].strip()
                break
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith(("MemTotal:", "MemAvailable:")):
                k, v = line.split(":")
                env[f"ram_{k.lower()}_gb"] = round(int(v.split()[0]) / 1024 ** 2, 2)
    except OSError:
        pass
    if device.type == "cuda":
        p = torch.cuda.get_device_properties(device)
        env["gpu_nome"] = p.name
        env["gpu_memoria_gb"] = round(p.total_memory / 1024 ** 3, 2)
    return env


def build_model(cfg) -> ED:
    net_cfg = load_net_config(None)
    in_ch = get_input_channels(net_cfg, cfg.historical_nums)
    enc, dec = get_network_params(False, cfg.input_height, cfg.input_width,
                                  input_channels=in_ch, net_cfg=net_cfg)
    cfg.net_cfg = net_cfg
    return ED(False, enc, dec, cfg.cls_thred, False,
              input_height=cfg.input_height, input_width=cfg.input_width)


def load_state(net, path: Path):
    info = torch.load(path, map_location="cpu", weights_only=False)
    sd = info.get("state_dict", info)
    sd = {(k[7:] if k.startswith("module.") else k): v for k, v in sd.items()}
    net.load_state_dict(sd)
    return info


def write_list(path: Path, events) -> str:
    path.write_text("\n".join(events) + "\n", encoding="utf-8")
    return str(path)


def make_dataset(data_root, split, list_file, cfg):
    return Dynamic2DFlood(data_root=str(data_root), split=split,
                          event_list_file=list_file, duration=cfg.duration,
                          location=cfg.location)


def atomic_save(obj, path: Path):
    tmp = path.with_suffix(path.suffix + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


class _NoBar:  # `main.model_forward` chama batch.set_postfix(...)
    def set_postfix(self, *_a, **_k):
        pass


# ─────────────────────── treino com as duas cabeças ────────────────────────

def _sem_mascara(reg, cls, thr=0.5):  # substitui YOLOXHead.correction_depth no treino
    return reg


def forward_duas_cabecas(net, input_t, states):
    """Igual a ED.forward, mas devolve profundidade E probabilidade."""
    x = input_t.permute(1, 0, 2, 3, 4)
    enc = net.encoder(x, list(states[:3]))
    out, dec = net.decoder(enc, list(states[3:]))
    out = net.head(out)  # (S, B, 2, H, W)
    return out[:, :, 0], out[:, :, 1], (*enc, *dec)


def model_forward_duas_cabecas(args, epoch, net, inputs, label, device, optimizer, lossfn):
    """Mesma agenda SWP de main.model_forward (get_window, prepare_labels,
    estados carregados entre janelas no modo rápido), com a perda nas 2 cabeças."""
    _, _, iter_indexes = urnn_main.get_window(args, inputs, label)
    iter_loss = urnn_main.initialize_loss_tracking()
    prev = None
    for ind in iter_indexes:
        iter_label = urnn_main.prepare_labels(label, ind, args, device)
        states = prev if prev is not None else tuple(initialize_states(
            device, input_height=args.input_height, input_width=args.input_width,
            net_cfg=args.net_cfg))
        optimizer.zero_grad()
        regs, clss = [], []
        for t in range(ind, ind + args.seq_num):
            x = preprocess_inputs(t, inputs, device, nums=args.historical_nums,
                                  rain_max=args.rain_max, cumsum_rain_max=args.cumsum_rain_max)
            reg, cls, states = forward_duas_cabecas(net, x, states)
            regs.append(reg); clss.append(cls)
        pred = {"reg": torch.cat(regs, 1), "cls": torch.cat(clss, 1)}
        losses = lossfn(pred, iter_label, epoch)
        losses["loss"].backward()
        urnn_main.update_losses(losses, iter_loss)
        if args.grad_clip > 0:
            torch.nn.utils.clip_grad_norm_(net.parameters(), args.grad_clip)
        optimizer.step()
        prev = tuple(s.detach() for s in states)
    return optimizer, iter_loss


# ─────────────────────────────── avaliação ─────────────────────────────────

def evaluate(net, dataset, cfg, device, label: str) -> dict:
    """Rollout completo de 36 passos por evento (igual ao test.py) + métricas."""
    loader = torch.utils.data.DataLoader(dataset, batch_size=1, shuffle=False,
                                         num_workers=0)
    if "correction_depth" in vars(net.head):  # avaliação sempre com a máscara original
        del net.head.correction_depth
    per_event = {}
    t0 = time.time()
    for inputs, target, event_dir in loader:
        inputs = to_device(inputs, device)
        out = urnn_test.Inference(net, inputs, device,
                                  historical_nums=cfg.historical_nums,
                                  rain_max=cfg.rain_max,
                                  cumsum_rain_max=cfg.cumsum_rain_max,
                                  input_height=cfg.input_height,
                                  input_width=cfg.input_width,
                                  net_cfg=cfg.net_cfg)
        pred_mm = r_MinMaxScaler(out, max=cfg.flood_max, min=0)
        gt_mm = target[0].numpy()
        name = os.path.basename(event_dir[0])
        per_event[name] = urnn_test.compute_metrics(pred_mm, gt_mm,
                                                    flood_thres=cfg.flood_thres)
    keys = ["R2", "RMSE", "MAE", "PeakR2", "CSI"]
    mean = {k: float(np.mean([m[k] for m in per_event.values()])) for k in keys}
    std = {k: float(np.std([m[k] for m in per_event.values()])) for k in keys}
    return {"conjunto": label, "eventos": per_event, "media": mean, "desvio": std,
            "segundos": round(time.time() - t0, 2)}


# ─────────────────────────────── treino ────────────────────────────────────

def train(cfg, run_dir: Path, device: torch.device):
    ckpt_last = run_dir / "last.pth.tar"
    ckpt_best = run_dir / "best.pth.tar"
    hist_path = run_dir / "history.csv"

    train_list = write_list(run_dir / "eventos_treino.txt", cfg.train_events)
    val_list = write_list(run_dir / "eventos_validacao.txt", cfg.val_events) \
        if cfg.val_events else None
    train_ds = make_dataset(cfg.data_root, "train", train_list, cfg)
    val_ds = make_dataset(cfg.data_root, "train", val_list, cfg) if val_list else None

    urnn_main.init_seeds(cfg.seed)
    net = build_model(cfg)
    optimizer = torch.optim.Adam(net.parameters(), lr=cfg.lr)
    scheduler = urnn_main.lr_schedule(optimizer, cfg.schedule_name, cfg.lr,
                                      cfg.warm_up_iter, cfg.epochs, lr_min=cfg.lr_min)
    lossfn = select_loss_function(cfg.loss_name, cfg.reduction)

    start_epoch, best, history = 0, float("inf"), []
    if cfg.resume and ckpt_last.exists():
        info = load_state(net, ckpt_last)
        optimizer.load_state_dict(info["optimizer"])
        start_epoch = info["epoch"] + 1
        best = info.get("best_val", float("inf"))
        history = info.get("history", [])
        for _ in range(start_epoch):  # LambdaLR não serializa a lambda
            scheduler.step()
        random.setstate(info["rng"]["python"])
        np.random.set_state(info["rng"]["numpy"])
        torch.set_rng_state(info["rng"]["torch"])
        print(f"[harness] retomando da época {start_epoch} (melhor val RMSE={best:.5f})")
    net = net.to(device)
    for st in optimizer.state.values():
        for k, v in st.items():
            if torch.is_tensor(v):
                st[k] = v.to(device)

    n_params = sum(p.numel() for p in net.parameters())
    status = {"situacao": "em_execucao", "epoca_inicial": start_epoch,
              "epocas_planejadas": cfg.epochs, "parametros": n_params}
    (run_dir / "status.json").write_text(json.dumps(status, indent=2))

    t_run = time.time()
    g = torch.Generator().manual_seed(cfg.seed)
    reason = "concluido"
    epoch = start_epoch - 1
    for epoch in range(start_epoch, cfg.epochs):
        net.train()
        if cfg.modo == "duas-cabecas":
            net.head.correction_depth = _sem_mascara
        t_ep = time.time()
        if device.type == "cuda":
            torch.cuda.reset_peak_memory_stats(device)
        g.manual_seed(cfg.seed + epoch)
        order = torch.randperm(len(train_ds), generator=g).tolist()
        loader = torch.utils.data.DataLoader(train_ds, batch_size=1, sampler=order,
                                             num_workers=0)
        sums = {"loss": [], "loss_reg": [], "loss_cls": []}
        for inputs, labels, _ in loader:
            inputs = to_device(inputs, device)
            labels = MinMaxScaler(labels, cfg.flood_max, 0)
            args = SimpleNamespace(**vars(cfg))  # model_forward altera window/seq
            if cfg.modo == "duas-cabecas":
                _, iter_loss = model_forward_duas_cabecas(args, epoch, net, inputs, labels,
                                                          device, optimizer, lossfn)
            else:
                _, iter_loss = urnn_main.model_forward(args, -1, _NoBar(), epoch, net,
                                                       inputs, labels, device,
                                                       optimizer, lossfn)
            for k in sums:
                sums[k].extend(iter_loss[k])
        lr_now = optimizer.param_groups[0]["lr"]
        scheduler.step()
        row = {"epoca": epoch + 1, "lr": lr_now,
               "perda_treino": float(np.mean(sums["loss"])),
               "perda_reg_treino": float(np.mean(sums["loss_reg"])),
               "perda_cls_treino": float(np.mean(sums["loss_cls"])),
               "seg_treino": round(time.time() - t_ep, 2)}
        if val_ds is not None and cfg.eval_every > 0 and \
                ((epoch + 1) % cfg.eval_every == 0 or epoch + 1 == cfg.epochs):
            ev = evaluate(net, val_ds, cfg, device, "validacao")
            row.update({f"val_{k}": v for k, v in ev["media"].items()})
            row["seg_val"] = ev["segundos"]
            if ev["media"]["RMSE"] < best:
                best = ev["media"]["RMSE"]
                atomic_save({"state_dict": net.state_dict(), "epoch": epoch,
                             "val": ev}, ckpt_best)
                row["melhor"] = 1
        row.update(proc_mem_mb())
        if device.type == "cuda":
            row["gpu_pico_mb"] = round(torch.cuda.max_memory_allocated(device) / 2 ** 20, 1)
        history.append(row)
        print("[época {epoca:>4}] perda={perda_treino:.6f} lr={lr:.5f} "
              "t={seg_treino:.1f}s rss={rss_mb}MB".format(**row)
              + (f" | val R2={row['val_R2']:.4f} RMSE={row['val_RMSE']:.4f}m "
                 f"CSI={row['val_CSI']:.4f}" if "val_R2" in row else ""), flush=True)

        atomic_save({"state_dict": net.state_dict(), "optimizer": optimizer.state_dict(),
                     "epoch": epoch, "best_val": best, "history": history,
                     "rng": {"python": random.getstate(), "numpy": np.random.get_state(),
                             "torch": torch.get_rng_state()}}, ckpt_last)
        _write_history(hist_path, history)

        elapsed_min = (time.time() - t_run) / 60
        if STOP_REQUESTED["flag"]:
            reason = f"interrompido por sinal {STOP_REQUESTED['signal']}"
            break
        if cfg.max_minutes and elapsed_min >= cfg.max_minutes and epoch + 1 < cfg.epochs:
            reason = (f"interrompido por orcamento de tempo ({cfg.max_minutes} min) "
                      f"apos a epoca {epoch + 1}")
            break

    status.update({"situacao": reason, "ultima_epoca_concluida": epoch + 1,
                   "minutos_nesta_sessao": round((time.time() - t_run) / 60, 2),
                   "melhor_val_RMSE_m": None if best == float("inf") else best})
    (run_dir / "status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False))
    print(f"[harness] {reason}. Histórico em {hist_path}")


def _write_history(path: Path, history):
    keys = []
    for r in history:
        keys += [k for k in r if k not in keys]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(history)


# ─────────────────────────────── CLI ───────────────────────────────────────

def parse():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, help="nome do experimento (pasta em resultados/)")
    p.add_argument("--out", default=str(HERE / "resultados"))
    p.add_argument("--data-root", default=str(DEFAULT_DATA))
    p.add_argument("--device", default="auto", help="auto | cpu | cuda | cuda:N | mps")
    p.add_argument("--threads", type=int, default=0, help="threads de CPU (0 = padrão do torch)")
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--eval-every", type=int, default=5, help="0 desliga a validação")
    p.add_argument("--max-minutes", type=float, default=0, help="orçamento de tempo (0 = sem limite)")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--modo", choices=["duas-cabecas", "original"], default="duas-cabecas",
                   help="duas-cabecas corrige o defeito do upstream; original reproduz a entrega")
    p.add_argument("--lr", type=float, default=0.01)
    p.add_argument("--lr-min", type=float, default=1e-4)
    p.add_argument("--warm-up", type=int, default=10)
    p.add_argument("--seq-num", type=int, default=9, help="passos por retropropagação (SWP)")
    p.add_argument("--train-limit", type=int, default=0, help="usar só N eventos de treino")
    p.add_argument("--val-events", default=",".join(VAL_DEFAULT),
                   help="eventos de treino reservados para validação (vírgulas; vazio = nenhum)")
    p.add_argument("--final-test", action="store_true",
                   help="avalia best.pth.tar (ou last) no conjunto de TESTE e encerra")
    p.add_argument("--evaluate", default="", help="checkpoint externo a avaliar (val + teste)")
    return p.parse_args()


def make_cfg(a) -> SimpleNamespace:
    all_train = [l.strip() for l in (CODE / "src/lib/dataset/location1_train.txt")
                 .read_text().splitlines() if l.strip()]
    test_events = [l.strip() for l in (CODE / "src/lib/dataset/location1_test.txt")
                   .read_text().splitlines() if l.strip()]
    val = [e for e in a.val_events.split(",") if e]
    assert set(val) <= set(all_train), "eventos de validação devem vir do treino"
    train = [e for e in all_train if e not in val]
    if a.train_limit:
        train = train[: a.train_limit]
    assert not (set(train) | set(val)) & set(test_events), "vazamento: evento de teste no treino"
    # Valores de configs/lite.yaml (UrbanFlood24 Lite, 10 min/passo, 36 passos).
    return SimpleNamespace(
        data_root=a.data_root, location="location1", duration=36, window_size=36,
        seq_num=a.seq_num, train_event=True, all_seq_train=False,
        full_window_size=False, wind_random=True, prewarming=False,
        input_height=128, input_width=128, historical_nums=3,
        flood_max=5000.0, rain_max=60.0, cumsum_rain_max=250.0, flood_thres=150.0,
        lr=a.lr, lr_min=a.lr_min, schedule_name="WarmUpCosineAnneal",
        warm_up_iter=a.warm_up, epochs=a.epochs, loss_name="FocalBCE_and_WMSE",
        reduction="mean", cls_thred=0.5, grad_clip=1.0, seed=a.seed,
        eval_every=a.eval_every, max_minutes=a.max_minutes, resume=a.resume,
        modo=a.modo,
        train_events=train, val_events=val, test_events=test_events)


def main():
    a = parse()
    if a.threads:
        torch.set_num_threads(a.threads)
    device = pick_device(a.device)
    cfg = make_cfg(a)
    run_dir = Path(a.out) / a.run
    run_dir.mkdir(parents=True, exist_ok=True)
    env = environment(device)
    print("[harness] ambiente:", json.dumps(env, ensure_ascii=False), flush=True)

    if a.evaluate or a.final_test:
        if a.evaluate:
            ck = Path(a.evaluate)
        else:
            ck = run_dir / "best.pth.tar"
            if not ck.exists():
                ck = run_dir / "last.pth.tar"
        net = build_model(cfg)
        info = load_state(net, ck)
        net = net.to(device)
        res = {"checkpoint": ck.name, "epoca_checkpoint": info.get("epoch"),
               "ambiente": env}
        if cfg.val_events:
            vl = write_list(run_dir / "eventos_validacao.txt", cfg.val_events)
            res["validacao"] = evaluate(net, make_dataset(cfg.data_root, "train", vl, cfg),
                                        cfg, device, "validacao")
        tl = write_list(run_dir / "eventos_teste.txt", cfg.test_events)
        res["teste"] = evaluate(net, make_dataset(cfg.data_root, "test", tl, cfg),
                                cfg, device, "teste")
        res.update(proc_mem_mb())
        name = "avaliacao_checkpoint_externo.json" if a.evaluate else "metricas_finais_teste.json"
        (run_dir / name).write_text(json.dumps(res, indent=2, ensure_ascii=False))
        for part in ("validacao", "teste"):
            if part in res:
                m = res[part]["media"]
                print(f"[{part}] R2={m['R2']:.4f} RMSE={m['RMSE']:.4f}m "
                      f"MAE={m['MAE']:.4f}m PeakR2={m['PeakR2']:.4f} CSI={m['CSI']:.4f}")
        return

    cfg_dump = {k: v for k, v in vars(cfg).items()}
    # caminho relativo à pasta do harness (não grava caminhos pessoais absolutos)
    cfg_dump["data_root"] = os.path.relpath(cfg.data_root, HERE)
    (run_dir / "config.json").write_text(json.dumps(cfg_dump, indent=2, ensure_ascii=False))
    (run_dir / ("ambiente.json" if not a.resume else
                f"ambiente-retomada-{dt.datetime.now():%Y%m%d-%H%M%S}.json")
     ).write_text(json.dumps(env, indent=2, ensure_ascii=False))
    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)
    train(cfg, run_dir, device)


if __name__ == "__main__":
    main()
