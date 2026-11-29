from monitor import load_config, ejecutar_monitoreo, export_csv, registrar_logs, filter_results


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
    print(f"\n[LOG] Guardado en: {registrar_logs(resultados)}")
    print(f"[CSV] Exportado en: {export_csv(resultados)}")
    filtro = input("\nFiltro opcional (nombre/IP/estado; Enter para todos): ")
    if filtro.strip():
        mostrar_resultados(filter_results(resultados, filtro))


if __name__ == "__main__":
    main()