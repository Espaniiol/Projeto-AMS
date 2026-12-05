"""Demonstração da regra de risco industrial do AMS."""

from ams.baseline import decidir


def main() -> None:
    leitura = dict(tipo="M", temperatura_ar=298.1, temperatura_processo=308.6,
                   rotacao=1551, torque=42.8, desgaste=210)
    print(f"resultado: risco de falha = {decidir(leitura)}")


if __name__ == "__main__":
    main()
