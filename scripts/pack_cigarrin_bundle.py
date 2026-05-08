from build_resource_handoff import build_handoff_for_resource


def pack_cigarrin() -> None:
    build_handoff_for_resource("cigarrin")


if __name__ == "__main__":
    try:
        pack_cigarrin()
    except KeyboardInterrupt:
        print("\nProceso cancelado por el usuario.")

# compatibilidad historica:
# python scripts/pack_cigarrin_bundle.py
# equivalente actual:
# python scripts/build_resource_handoff.py --resource cigarrin
