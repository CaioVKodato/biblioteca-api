"""Cálculo de multas por atraso na devolução."""


class MultaService:
    def __init__(self, valor_por_dia=2.0, teto=50.0):
        self.valor_por_dia = valor_por_dia
        self.teto = teto

    def dias_de_atraso(self, data_prevista, data_devolucao):
        atraso = (data_devolucao - data_prevista).days
        return max(atraso, 0)

    def calcular(self, data_prevista, data_devolucao):
        """Multa = dias de atraso x valor por dia, limitada ao teto."""
        valor = self.dias_de_atraso(data_prevista, data_devolucao) * self.valor_por_dia
        return round(min(valor, self.teto), 2)
