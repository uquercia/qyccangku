import importlib


def main():
    modules = [
        "fig01_attr_positive_rates",
        "fig02_attr_correlation_heatmap",
        "fig03_geometric_distributions",
        "fig04_geometric_boxplots",
        "fig05_gender_attribute_compare",
        "fig06_positive_attr_count_distribution",
        "fig07_identity_frequency_distribution",
        "fig08_area_vs_eye_scatter",
    ]
    for name in modules:
        m = importlib.import_module(name)
        if hasattr(m, "main"):
            print(f"Running {name}...")
            m.main()


if __name__ == "__main__":
    main()
