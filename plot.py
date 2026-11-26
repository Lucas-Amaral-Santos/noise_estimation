from matplotlib import pyplot as plt

def plot_counts(counts, path):
    keys = sorted(counts)
    plt.figure(figsize=(25, 5))
    plt.bar(keys, [counts[k] for k in keys])
    plt.xlabel("Measured Bitstring")
    plt.ylabel("Quantidade")
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()