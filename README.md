# EDROM Behaviour — Desafio 4: Dois robôs

Solução do desafio **“Dois robôs: quem vai na bola”**, baseada estritamente no enunciado do processo seletivo EDROM Behaviour.

## Objetivo

A cada instante, estimar a posição global da bola a partir das leituras locais dos robôs R1 e R2 e atribuir exatamente um papel de `atacante` e um de `defensor`.

## Estrutura

```text
.
├── modelos/
│   └── desafio4_papeis.py
├── graficos/
│   ├── gerar_grafico_desafio4.py
│   └── posicao_bola_real_vs_estimada.svg
├── apresentacao/
│   └── GUIA_APRESENTACAO.md
└── requirements.txt
```

## Requisitos

Python 3.10 ou superior. Instale as dependências na raiz do projeto:

```bash
python -m pip install -r requirements.txt
```

## Preparar o kit oficial para avaliação

Para reproduzir a avaliação oficial, copie do ZIP original do EDROM apenas estes itens para a raiz deste repositório:

- `conferir.py`
- `dados/dois_robos.csv` (crie a pasta `dados/` se necessário)

Em seguida, execute na raiz:

```bash
python conferir.py 4
```

O modelo deste repositório será importado pelo avaliador oficial. Os dados reais/gabarito não são usados como entrada pelo modelo.

## Gerar o gráfico exigido

Na raiz do projeto:

```bash
python graficos/gerar_grafico_desafio4.py
```

O script gera `graficos/posicao_bola_real_vs_estimada.png` (versão detalhada) e `graficos/posicao_bola_real_vs_estimada.svg` (versão vetorial leve), comparando X e Y estimados com os valores reais ao longo do tempo, nos seis episódios.

## Como a solução funciona

1. Converte cada leitura polar local em coordenadas globais: `angulo_global = theta + bola_ang`, `x = robo_x + distancia*cos(angulo_global)` e `y = robo_y + distancia*sin(angulo_global)`.
2. Quando os dois robôs veem a bola, combina as estimativas com pesos 90% para R1 e 10% para R2. Essa ponderação foi escolhida após comparar os erros das leituras no conjunto fornecido; R1 apresentou menor erro médio nesse conjunto: 0,205 m de MAE e 94,7% de cobertura, contra 0,572 m e 67,9% de cobertura de R2.
3. Quando só um robô vê a bola, usa a estimativa disponível. Quando nenhum vê, retorna `None` para a posição estimada.
4. Escolhe como atacante o robô cuja posição está mais próxima da bola estimada. Uma margem de 0,30 m é exigida para trocar o atacante atual, reduzindo alternâncias causadas por pequenas oscilações. No teste do kit, a margem reduziu as trocas de 17,3 para 6,0 por minuto e elevou o acerto de papel de 97,6% para 98,3%.
5. Mantém exatamente um atacante e um defensor em todos os instantes.

## Resultado no kit fornecido

Execução de `python conferir.py 4` após a implementação:

- exatamente um atacante: **100,0%** do tempo;
- atacante é o robô mais perto da bola: **98,3%** do tempo;
- trocas de papel: **6,0 por minuto**;
- erro médio da posição estimada da bola: **0,21 m**;
- cobertura da estimativa: **97%** do tempo.

Como referência, o ponto de partida do kit obteve 89,5% para a escolha do robô mais perto, 6,7 trocas por minuto e não estimava a posição da bola. Os números são resultados apenas dos seis episódios sintéticos fornecidos, não uma garantia para partidas novas.

## Limitações conhecidas

- A ponderação 90/10 reflete o desempenho observado nos dados fornecidos; não é uma garantia de que R1 será sempre mais confiável em outros jogos ou robôs.
- Se apenas R2 enxergar a bola, a posição estimada depende integralmente dessa leitura.
- Quando nenhum robô enxerga a bola, a posição não é estimada; o papel anterior é mantido para evitar uma troca arbitrária.
- A histerese de 0,30 m reduz trocas, mas pode atrasar uma mudança legítima de atacante quando a vantagem do outro robô é pequena.
- As coordenadas reais são usadas apenas na avaliação e na geração do gráfico, nunca como entrada do decisor.

## Escopo do repositório

Este repositório contém somente os artefatos do **Desafio 4**. O arquivo de dados e o avaliador permanecem no ZIP oficial e são copiados localmente apenas quando for necessário reproduzir a avaliação. Nenhum código ou dado dos outros desafios foi incluído.
