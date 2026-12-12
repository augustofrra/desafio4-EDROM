# Guia de apresentação — Desafio 4

## Problema

Dois robôs do mesmo time recebem medições da bola a partir de referenciais locais diferentes. O sistema precisa estimar uma posição comum no campo e escolher um único atacante, deixando o outro como defensor.

## Transformação para o referencial global

Para cada robô, a leitura fornece posição `(x, y)`, orientação `theta`, distância até a bola `bola_dist` e ângulo relativo `bola_ang`.

A direção global da bola é `theta + bola_ang`. Assim:

- `bola_x = x + bola_dist * cos(theta + bola_ang)`
- `bola_y = y + bola_dist * sin(theta + bola_ang)`

O sinal positivo de `bola_ang` representa a esquerda, conforme o enunciado.

## Combinação das leituras

Quando ambos veem a bola, a solução usa uma média ponderada: 90% da estimativa de R1 e 10% da estimativa de R2. A análise exploratória do conjunto fornecido mostrou MAE de 0,205 m e cobertura de 94,7% para R1, contra MAE de 0,572 m e cobertura de 67,9% para R2. O peso favorece a leitura empiricamente mais estável, sem descartar completamente a segunda.

Se apenas um robô vê a bola, sua estimativa é usada. Se nenhum vê, `bola_x` e `bola_y` retornam `None`.

## Escolha de atacante e defensor

Com uma posição global estimada, calcula-se a distância de cada robô até ela. O mais próximo é o candidato a atacante. Para evitar alternância por ruído, o atacante atual só é substituído quando o outro robô está pelo menos 0,30 m mais perto.

A solução sempre devolve exatamente um `atacante` e um `defensor`. Se a bola não está visível para nenhum robô, conserva o papel anterior; no início, usa R1 como padrão.

## Evidências e validação

- Execute `python conferir.py 4` para obter as métricas oficiais.
- Execute `python graficos/gerar_grafico_desafio4.py` para gerar o gráfico de X e Y estimados e reais ao longo do tempo.
- O avaliador compara os papéis com `mais_perto_real` e mede o erro da posição estimada usando `bola_x_real` e `bola_y_real`. Esses campos são gabarito e não são usados pelo modelo.

## Resultados observados no kit

A avaliação oficial apresentou:

- 100,0% do tempo com exatamente um atacante;
- 98,3% de acerto na escolha do robô mais perto;
- 6,0 trocas de papel por minuto;
- erro médio de posição de 0,21 m, com estimativa em 97% do tempo.

O ponto de partida do kit acertava 89,5% na escolha do robô mais perto, fazia 6,7 trocas por minuto e não estimava a posição da bola. Sem histerese, a regra de proximidade estimada teve 97,6% de acerto e 17,3 trocas por minuto; a margem de 0,30 m reduziu as trocas para 6,0 por minuto e o acerto ficou em 98,3%. A comparação é feita nos dados sintéticos fornecidos.

## Limitações e decisões conscientes

1. Os pesos 90/10 são empíricos e podem não se manter em outro robô, câmera, calibração ou ambiente.
2. Se só R2 observar a bola, o resultado pode ficar menos preciso, pois a leitura de R2 teve maior erro no conjunto analisado.
3. Se nenhum robô observar a bola, não há estimativa nova; o sistema mantém o último atacante, mas retorna posição desconhecida.
4. A histerese reduz trocas desnecessárias, mas introduz atraso quando a vantagem do outro robô é inferior a 0,30 m.
5. O conjunto é sintético e limitado a seis episódios. O desempenho nele não garante generalização para partidas reais.

## O que foi evitado

As colunas `bola_x_real`, `bola_y_real` e `mais_perto_real` são usadas somente pelo avaliador e pelo gráfico. O decisor recebe apenas posição, orientação e medições locais dos dois robôs.
