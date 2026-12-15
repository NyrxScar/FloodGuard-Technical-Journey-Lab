"""Protótipo de failover de comunicação LoRaWAN -> Meshtastic (etapa 2026-12).

O QUE ISTO É: um protótipo de software, determinístico e testado, da lógica que
a PoC só rotulava (`network_status` fixo por cenário, revisão técnica R4).
O QUE ISTO NÃO É: código de rádio. Os enlaces são SIMULADOS (`EnlaceSimulado`).
Nada aqui foi testado com gateway LoRaWAN, nó Meshtastic ou hardware real.

Mecanismos:
* estado da conexão e detecção de falha: confirmação (ACK) por envio;
* debounce: só troca de enlace após N falhas consecutivas (evita oscilar por
  uma perda isolada);
* histerese de retorno: volta ao primário após M sondagens bem-sucedidas;
* indisponibilidade dupla: guarda mensagens numa fila limitada
  (store-and-forward) e reenvia em ordem quando algum enlace volta;
* duplicatas: o receptor descarta `message_id` já visto (cache LRU);
* integridade: cada quadro leva CRC-32 do conteúdo; quadro corrompido é rejeitado;
* registro: toda transição e todo descarte vira um evento com o "tick" lógico.

Os rótulos de estado são os mesmos do contrato JSON da PoC:
connected | debouncing | fallback_active | unavailable.

Uso:
    python failover_comunicacao.py      # roda o cenário de demonstração
"""
from __future__ import annotations

import json
import random
import zlib
from collections import OrderedDict, deque
from dataclasses import dataclass, field


class ErroIntegridade(ValueError):
    """Quadro com CRC divergente ou formato inválido."""


# ─────────────────────────── quadro com integridade ─────────────────────────

def codificar(payload: dict) -> bytes:
    """JSON compacto + '|' + CRC-32 em hexadecimal (8 caracteres)."""
    corpo = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    return corpo + b"|" + f"{zlib.crc32(corpo):08x}".encode()


def decodificar(quadro: bytes) -> dict:
    try:
        corpo, crc = quadro.rsplit(b"|", 1)
    except ValueError as e:
        raise ErroIntegridade("quadro sem CRC") from e
    if f"{zlib.crc32(corpo):08x}".encode() != crc:
        raise ErroIntegridade("CRC divergente: quadro corrompido")
    return json.loads(corpo)


# ─────────────────────────── enlaces simulados ──────────────────────────────

@dataclass
class EnlaceSimulado:
    """Enlace com falhas programáveis. `fora_do_ar` contém ticks sem ACK;
    `perda` é a probabilidade de perda aleatória (semente fixa)."""
    nome: str
    fora_do_ar: set = field(default_factory=set)
    perda: float = 0.0
    corromper_em: set = field(default_factory=set)
    semente: int = 0
    entregues: list = field(default_factory=list)

    def __post_init__(self):
        self._rng = random.Random(self.semente)

    def enviar(self, quadro: bytes, tick: int) -> bool:
        if tick in self.fora_do_ar or self._rng.random() < self.perda:
            return False
        if tick in self.corromper_em:  # entrega bytes alterados, mas "confirma"
            quadro = quadro[:-1] + (b"0" if quadro[-1:] != b"0" else b"1")
        self.entregues.append(quadro)
        return True

    def sondar(self, tick: int) -> bool:
        return tick not in self.fora_do_ar


# ─────────────────────────── controlador de failover ────────────────────────

@dataclass
class ControladorFailover:
    primario: EnlaceSimulado
    secundario: EnlaceSimulado
    falhas_para_trocar: int = 3      # debounce
    sucessos_para_voltar: int = 3    # histerese
    capacidade_fila: int = 50
    estado: str = "connected"
    eventos: list = field(default_factory=list)

    def __post_init__(self):
        self._falhas = 0
        self._sucessos_primario = 0
        self.fila: deque = deque()

    @property
    def ativo(self) -> EnlaceSimulado:
        return self.secundario if self.estado == "fallback_active" else self.primario

    def _mudar(self, novo: str, tick: int, motivo: str):
        if novo != self.estado:
            self.eventos.append({"tick": tick, "evento": "transicao", "de": self.estado,
                                 "para": novo, "motivo": motivo})
            self.estado = novo

    def _tentar(self, quadro: bytes, tick: int) -> bool:
        """Uma tentativa no enlace ativo, atualizando o debounce."""
        if self.estado in ("connected", "debouncing"):
            if self.primario.enviar(quadro, tick):
                self._falhas = 0
                self._mudar("connected", tick, "ACK do primário")
                return True
            self._falhas += 1
            if self._falhas < self.falhas_para_trocar:
                self._mudar("debouncing", tick, f"{self._falhas} falha(s) consecutiva(s)")
                return False
            self._mudar("fallback_active", tick,
                        f"{self._falhas} falhas consecutivas no primário")
            self._sucessos_primario = 0
        if self.estado == "fallback_active":
            if self.secundario.enviar(quadro, tick):
                return True
            self._mudar("unavailable", tick, "secundário também sem ACK")
            return False
        # unavailable: tenta os dois, primário primeiro
        for enlace, estado in ((self.primario, "connected"), (self.secundario, "fallback_active")):
            if enlace.enviar(quadro, tick):
                self._falhas = 0
                self._mudar(estado, tick, f"{enlace.nome} voltou a confirmar")
                return True
        return False

    def tick(self, tick: int, payload: dict | None = None):
        """Avança um passo: sonda o primário (histerese), drena a fila, envia."""
        if self.estado == "fallback_active":
            if self.primario.sondar(tick):
                self._sucessos_primario += 1
                if self._sucessos_primario >= self.sucessos_para_voltar:
                    self._falhas = 0
                    self._mudar("connected", tick,
                                f"{self._sucessos_primario} sondagens OK no primário")
            else:
                self._sucessos_primario = 0
        if payload is not None:
            if len(self.fila) >= self.capacidade_fila:
                perdido = self.fila.popleft()
                self.eventos.append({"tick": tick, "evento": "descarte_fila_cheia",
                                     "message_id": decodificar(perdido)["message_id"]})
            self.fila.append(codificar(payload))
        while self.fila:
            if self._tentar(self.fila[0], tick):
                self.fila.popleft()
            else:
                if self.estado == "unavailable":
                    self.eventos.append({"tick": tick, "evento": "enfileirado",
                                         "pendentes": len(self.fila)})
                break


# ─────────────────────────── receptor com deduplicação ──────────────────────

@dataclass
class Receptor:
    capacidade_cache: int = 1000
    aceitos: list = field(default_factory=list)
    eventos: list = field(default_factory=list)

    def __post_init__(self):
        self._vistos: OrderedDict = OrderedDict()

    def receber(self, quadro: bytes) -> bool:
        try:
            msg = decodificar(quadro)
        except ErroIntegridade as e:
            self.eventos.append({"evento": "rejeitado_integridade", "motivo": str(e)})
            return False
        mid = msg["message_id"]
        if mid in self._vistos:
            self._vistos.move_to_end(mid)
            self.eventos.append({"evento": "duplicata_descartada", "message_id": mid})
            return False
        self._vistos[mid] = True
        if len(self._vistos) > self.capacidade_cache:
            self._vistos.popitem(last=False)
        self.aceitos.append(msg)
        return True


# ─────────────────────────── demonstração ───────────────────────────────────

def cenario_demonstracao():
    """Primário cai nos ticks 3–9; os dois caem nos ticks 6–7; primário volta no 10."""
    lorawan = EnlaceSimulado("lorawan", fora_do_ar=set(range(3, 10)))
    mesh = EnlaceSimulado("meshtastic", fora_do_ar={6, 7})
    ctl = ControladorFailover(lorawan, mesh, falhas_para_trocar=2, sucessos_para_voltar=2)
    linha = []
    for t in range(14):
        ctl.tick(t, {"message_id": f"m{t:02d}", "station_id": "ATG_BLU_001",
                     "water_level_m": round(1.0 + 0.1 * t, 2)})
        linha.append((t, ctl.estado, len(ctl.fila)))
    rx = Receptor()
    for q in lorawan.entregues + mesh.entregues + mesh.entregues[:2]:  # reenvio duplicado
        rx.receber(q)
    return ctl, rx, linha


if __name__ == "__main__":
    ctl, rx, linha = cenario_demonstracao()
    print("tick  estado            fila")
    for t, e, f in linha:
        print(f"{t:>4}  {e:<16}  {f}")
    print("\nTransições:")
    for ev in ctl.eventos:
        if ev["evento"] == "transicao":
            print(f"  t={ev['tick']:>2}: {ev['de']} -> {ev['para']} ({ev['motivo']})")
    ids = sorted(m["message_id"] for m in rx.aceitos)
    print(f"\nReceptor: {len(rx.aceitos)} mensagens únicas aceitas de 14 geradas; "
          f"{sum(e['evento'] == 'duplicata_descartada' for e in rx.eventos)} duplicatas descartadas")
    print("Faltando:", sorted(set(f"m{t:02d}" for t in range(14)) - set(ids)) or "nenhuma")
