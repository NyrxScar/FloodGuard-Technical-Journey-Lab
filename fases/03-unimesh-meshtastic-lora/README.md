# Fase 3: Meshtastic, LoRa e redes mesh (estudo para a rede UniMesh)

| | |
|---|---|
| **Período** | sem data no acervo. Pela ordem das atividades, **inferido** entre dez/2025 e jan/2026 (a confirmar) |
| **Status** | **Estudado**: respostas conceituais; não há hardware nem código |
| **Autoria** | Respostas: Nyrx. Enunciado: orientadores. Apostila: Prof. Lucas Moreira de Lacerda (publicação autorizada) |
| **Entrega** | [`entrega/rede-unimesh-respostas.md`](entrega/rede-unimesh-respostas.md) (mesmo conteúdo do [PDF](entrega/rede-unimesh-respostas.pdf)) |

## Contexto e problema
Em enchentes, energia, internet e rede celular costumam cair justamente quando a
comunicação é mais necessária. A **UniMesh** é a rede de comunicação resiliente
do projeto, baseada em LoRa e Meshtastic.

## Objetivos
Responder, de forma simples e direta, a sete perguntas:
1. O que é o Meshtastic.
2. O que é o LoRa e por que ele alcança longas distâncias.
3. O que é uma rede mesh.
4. Quais dispositivos existem e como diferem.
5. Uma vantagem e uma desvantagem do LoRa.
6. Um caso real de uso.
7. Como seria um dispositivo UniMesh em Santa Catarina.

## Conceitos e tecnologias
Modulação CSS (*Chirp Spread Spectrum*); faixas sub-GHz; taxa de dados × alcance;
topologia mesh × estrela (LoRaWAN); dispositivos T-Beam, Heltec e T-Echo.
Ver [tutorial LoRa e Meshtastic](../../materiais-educacionais/tutoriais/04-lora-meshtastic-e-mesh.md).

## O que foi realizado
Respostas às sete perguntas, com fontes (Reddit, meshmap.net). Destaques:
- O LoRa alcança longas distâncias por usar CSS em sub-GHz com baixa taxa de
  dados e alta sensibilidade do receptor.
- **Desvantagem** apontada: a taxa de transmissão é muito baixa, o que só
  permite mensagens pequenas. Essa restrição motiva a compactação do payload na PoC.
- Visão para SC: o mapa Meshtastic mostrava apenas sete nós ativos no estado, o
  que deixa espaço para uma rede UniMesh em áreas de desastre recorrente.

## Metodologia, procedimentos e código
Pesquisa na documentação oficial, em vídeos e em comunidades. Não há código nem hardware.

## Resultados, evidências e interpretação
As respostas mostram domínio **conceitual** correto da distinção entre mesh e
infraestrutura central. A diferença entre **Meshtastic (malha) e LoRaWAN
(estrela de estrelas)**, cobrada depois na Fase 8 e na banca, ainda não aparece
explicitamente aqui.

## Dificuldades, limitações e soluções
- Nenhuma medida real de alcance, consumo ou tamanho de pacote.
- As datas da atividade não constam no acervo.
- A apostila UniMESH, de abril de 2026, descreve o protótipo de bancada (JSON →
  mensagem curta → placa LoRa via Meshtastic). Ela é **material de apoio**, não um
  experimento executado pela Nyrx.

## Aprendizados
A restrição de banda do LoRa é uma condição de projeto. Ela orientou decisões
posteriores: o payload enxuto, a separação entre mensagem de alerta e dado completo
e o modo de contingência.

## Relação com outras fases
**Fase 4** (rede mesh na arquitetura), **Fase 8** (JSON e alertas) e **PoC**
(estados de rede e compactação).

## Material
- [Apostila Técnica UniMESH v1.0](material-de-apoio/apostila-unimesh-validacao-prototipo-v1.pdf) (Lacerda, 17/04/2026; 38 p.)
- Enunciado (local, não versionado): `material-orientadores/atividade-estudo-meshtastic-lora-mesh.eml.txt`

## Referências
[Meshtastic, LoRaWAN e mesh](../../docs/referencias.md#documentação-técnica-oficial).
