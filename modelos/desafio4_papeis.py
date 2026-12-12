"""Desafio 4 - Dois robos: estimativa da bola e distribuicao de papeis.

Cada leitura polar local e transformada para o referencial global do campo.
Quando os dois robos veem a bola, as estimativas sao combinadas dando maior
peso ao R1, cuja leitura apresentou menor erro no conjunto de validacao.
A escolha do atacante usa a distancia de cada robo ate a bola estimada e uma
histerese para evitar trocas por pequenas oscilacoes.
"""
from math import cos, sin, hypot, isfinite


class DecisorPapeis:
    """Decide papeis e estima a bola; chamado a 10 Hz pelo avaliador."""

    PESO_R1 = 0.90
    MARGEM_TROCA_M = 0.30

    def __init__(self):
        self.atacante_atual = None

    @staticmethod
    def _estimar_por_robo(robo):
        """Converte distancia/angulo locais em coordenadas globais (x, y)."""
        valores = (robo.get('x'), robo.get('y'), robo.get('theta'),
                   robo.get('bola_dist'), robo.get('bola_ang'))
        if any(v is None for v in valores):
            return None
        x, y, theta, distancia, angulo = valores
        if not all(isfinite(float(v)) for v in valores) or distancia < 0:
            return None
        angulo_global = theta + angulo
        return (x + distancia * cos(angulo_global),
                y + distancia * sin(angulo_global))

    def _combinar_estimativas(self, e1, e2):
        if e1 is not None and e2 is not None:
            w = self.PESO_R1
            return (w * e1[0] + (1 - w) * e2[0],
                    w * e1[1] + (1 - w) * e2[1])
        if e1 is not None:
            return e1
        if e2 is not None:
            return e2
        return None

    def _escolher_atacante(self, r1, r2, bola):
        if bola is None:
            if self.atacante_atual is None:
                self.atacante_atual = 'r1'
            return self.atacante_atual

        d1 = hypot(bola[0] - r1['x'], bola[1] - r1['y'])
        d2 = hypot(bola[0] - r2['x'], bola[1] - r2['y'])
        candidato = 'r1' if d1 <= d2 else 'r2'

        if self.atacante_atual is None:
            self.atacante_atual = candidato
        elif candidato != self.atacante_atual:
            distancia_atual = d1 if self.atacante_atual == 'r1' else d2
            distancia_candidata = d1 if candidato == 'r1' else d2
            if distancia_atual - distancia_candidata >= self.MARGEM_TROCA_M:
                self.atacante_atual = candidato
        return self.atacante_atual

    def passo(self, t, r1, r2):
        """Retorna (papel_r1, papel_r2, bola_x, bola_y)."""
        e1 = self._estimar_por_robo(r1)
        e2 = self._estimar_por_robo(r2)
        bola = self._combinar_estimativas(e1, e2)
        atacante = self._escolher_atacante(r1, r2, bola)

        papeis = (('atacante', 'defensor') if atacante == 'r1'
                  else ('defensor', 'atacante'))
        if bola is None:
            return papeis[0], papeis[1], None, None
        return papeis[0], papeis[1], float(bola[0]), float(bola[1])
