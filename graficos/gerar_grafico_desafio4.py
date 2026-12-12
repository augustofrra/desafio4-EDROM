"""Gera o grafico de posicao estimada e real da bola para o Desafio 4."""
from pathlib import Path
import sys
import pandas as pd
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'modelos'))
from desafio4_papeis import DecisorPapeis


def leituras(linha, prefixo):
    return {
        'x': linha[f'{prefixo}_x'],
        'y': linha[f'{prefixo}_y'],
        'theta': linha[f'{prefixo}_theta'],
        'bola_dist': linha[f'{prefixo}_bola_dist'],
        'bola_ang': linha[f'{prefixo}_bola_ang'],
    }


def gerar():
    dados = pd.read_csv(RAIZ / 'dados' / 'dois_robos.csv')
    estimativas = []
    for episodio, grupo in dados.groupby('episodio', sort=True):
        decisor = DecisorPapeis()
        for _, linha in grupo.iterrows():
            saida = decisor.passo(
                linha['t'], leituras(linha, 'r1'), leituras(linha, 'r2')
            )
            estimativas.append((episodio, linha['t'], saida[2], saida[3]))

    est = pd.DataFrame(estimativas, columns=['episodio', 't', 'bola_x_est', 'bola_y_est'])
    dados = dados.merge(est, on=['episodio', 't'], how='left')
    episodios = sorted(dados['episodio'].unique())
    fig, axes = plt.subplots(len(episodios), 2, figsize=(15, 3.1 * len(episodios)))
    if len(episodios) == 1:
        axes = [axes]

    for linha_axes, episodio in zip(axes, episodios):
        grupo = dados[dados.episodio == episodio]
        ax = linha_axes[0]
        ax.plot(grupo.t, grupo.bola_x_real, label='Real', linewidth=1.5)
        ax.plot(grupo.t, grupo.bola_x_est, label='Estimado', linewidth=1.0)
        ax.set_title(f'Episódio {episodio} — coordenada X')
        ax.set_ylabel('X (m)')
        ax.grid(True, alpha=0.25)
        ax.legend(loc='best')

        ax = linha_axes[1]
        ax.plot(grupo.t, grupo.bola_y_real, label='Real', linewidth=1.5)
        ax.plot(grupo.t, grupo.bola_y_est, label='Estimado', linewidth=1.0)
        ax.set_title(f'Episódio {episodio} — coordenada Y')
        ax.set_ylabel('Y (m)')
        ax.grid(True, alpha=0.25)
        ax.legend(loc='best')
        for a in linha_axes:
            a.set_xlabel('Tempo (s)')

    fig.suptitle('Desafio 4 — posição real e estimada da bola', fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, 0.99))
    destino = RAIZ / 'graficos' / 'posicao_bola_real_vs_estimada.png'
    fig.savefig(destino, dpi=160, bbox_inches='tight')
    gerar_svg_compacto(dados, destino.with_suffix('.svg'))
    print(f'Gráfico salvo em: {destino.relative_to(RAIZ)}')


def gerar_svg_compacto(dados, destino):
    """Gera uma versão vetorial leve do gráfico, amostrada a cada 5 segundos."""
    largura, altura = 1120, 1210
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#222}.titulo{font-size:19px;font-weight:bold}.sub{font-size:13px}.eixo{stroke:#aaa;stroke-width:1}.grade{stroke:#ddd;stroke-width:1}.real{fill:none;stroke:#2463a6;stroke-width:1.8}.est{fill:none;stroke:#e87522;stroke-width:1.5}</style>',
        '<text x="560" y="27" text-anchor="middle" class="titulo">Desafio 4 — posição real e estimada da bola</text>',
    ]
    for idx, ep in enumerate(sorted(dados.episodio.unique())):
        grupo = dados[dados.episodio == ep].iloc[::50]
        y0 = 45 + idx * 190
        for col, chave, rotulo in [(0, 'bola_x', 'X (m)'), (1, 'bola_y', 'Y (m)')]:
            x0, pw, ph = 55 + col * 540, 480, 135
            real = grupo[f'{chave}_real'].astype(float).to_numpy()
            est = grupo[f'{chave}_est'].astype(float).to_numpy()
            tempo = grupo.t.astype(float).to_numpy()
            valores = list(real) + [v for v in est if pd.notna(v)]
            ymin, ymax = min(valores), max(valores)
            margem = max((ymax-ymin)*0.08, 0.15)
            ymin, ymax = ymin-margem, ymax+margem

            def pontos(valores_linha):
                pontos_linha = []
                for tt, valor in zip(tempo, valores_linha):
                    if pd.isna(valor):
                        continue
                    xx = x0 + 42 + (tt/60)*pw
                    yy = y0 + 22 + ph - ((valor-ymin)/(ymax-ymin))*ph
                    pontos_linha.append(f'{xx:.1f},{yy:.1f}')
                return ' '.join(pontos_linha)

            for frac in (0, .5, 1):
                yy = y0 + 22 + ph - frac*ph
                partes.append(f'<line x1="{x0+42}" y1="{yy:.1f}" x2="{x0+42+pw}" y2="{yy:.1f}" class="grade"/>')
            partes.append(f'<line x1="{x0+42}" y1="{y0+22}" x2="{x0+42}" y2="{y0+22+ph}" class="eixo"/>')
            partes.append(f'<line x1="{x0+42}" y1="{y0+22+ph}" x2="{x0+42+pw}" y2="{y0+22+ph}" class="eixo"/>')
            partes.append(f'<text x="{x0+42}" y="{y0+14}" class="sub">Episódio {ep} — {rotulo}</text>')
            partes.append(f'<polyline points="{pontos(real)}" class="real"/>')
            partes.append(f'<polyline points="{pontos(est)}" class="est"/>')
            partes.append(f'<text x="{x0+42}" y="{y0+174}" class="sub">0 s</text><text x="{x0+42+pw}" y="{y0+174}" text-anchor="end" class="sub">60 s</text>')
            partes.append(f'<text x="{x0+5}" y="{y0+95}" class="sub">{rotulo}</text>')
    partes.extend([
        '<line x1="455" y1="35" x2="485" y2="35" class="real"/>',
        '<text x="490" y="39" class="sub">Real</text>',
        '<line x1="560" y1="35" x2="590" y2="35" class="est"/>',
        '<text x="595" y="39" class="sub">Estimado</text>',
        '</svg>',
    ])
    destino.write_text('\n'.join(partes), encoding='utf-8')


if __name__ == '__main__':
    gerar()
