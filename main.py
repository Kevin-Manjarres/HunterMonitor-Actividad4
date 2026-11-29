from monitor import load_config, ejecutar_monitoreo


def mostrar_resultados(resultados):
    print("\n=== HUNTER MONITOR ===")
    print(f"{'EQUIPO':<25} {'HOST':<16} {'TIPO':<6} {'ESTADO':<8} DETALLE")
    print("-" * 75)
    for r in resultados:
        print(f"{r['nombre']:<25} {r['host']:<16} {r['tipo']:<6} {r['estado']:<8} {r['detalle']}")


def main():
    config = load_config("config.json")
    resultados = ejecutar_monitoreo(config)
    mostrar_resultados(resultados)


if __name__ == "__main__":
    main()