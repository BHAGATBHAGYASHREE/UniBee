import os, json, shutil, datetime

os.environ.update(
    TF_NUM_INTRAOP_THREADS="3", TF_NUM_INTEROP_THREADS="1", MPLBACKEND="Agg"
)
import tensorflow as tf, numpy as np, pandas as pd
from tensorflow import keras as K
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from pathlib import Path
import matplotlib.pyplot as plt, seaborn as sns

M = Path("ai/models")
A = Path("artifacts/metrics")
df = pd.read_csv("ai/datasets/intents.csv")
labels = list(df.intent.unique())
(M / "labels.json").write_text(json.dumps(labels))


def split(name):
    d = df[df.split == name]
    return tf.constant(d.question.tolist()), np.array(
        [labels.index(x) for x in d.intent]
    )


x, y = split("train")
v, w = split("validation")
runs = []
for name, units, dim, drop, lr, batch, epochs in [
    ("Pooling", 0, 64, 0.2, 0.005, 16, 25),
    ("LSTM", 48, 96, 0.35, 0.003, 32, 35),
    ("BiLSTM", 64, 128, 0.3, 0.001, 32, 50),
]:
    K.utils.set_random_seed(42)
    L = K.layers
    vec = L.TextVectorization(max_tokens=5000, output_sequence_length=40)
    vec.adapt(x)
    encoder = L.GlobalAveragePooling1D() if not units else L.LSTM(units)
    if name == "BiLSTM":
        encoder = L.Bidirectional(encoder)
    model = K.Sequential(
        [
            K.Input(shape=(), dtype="string"),
            vec,
            L.Embedding(vec.vocabulary_size(), dim, mask_zero=True),
            encoder,
            L.Dropout(drop),
            L.Dense(64, activation="relu"),
            L.Dense(12, activation="softmax"),
        ]
    )
    model.compile(
        K.optimizers.Adam(lr), "sparse_categorical_crossentropy", metrics=["accuracy"]
    )

    class Score(K.callbacks.Callback):
        def on_epoch_end(self, epoch, logs=None):
            logs["val_macro_f1"] = f1_score(
                w, np.argmax(self.model(v, training=False), axis=1), average="macro"
            )

    path = M / (name + ".keras")
    C = K.callbacks
    h = model.fit(
        x,
        y,
        validation_data=(v, w),
        epochs=epochs,
        batch_size=batch,
        verbose=2,
        callbacks=[
            Score(),
            C.ModelCheckpoint(
                path, monitor="val_macro_f1", mode="max", save_best_only=True
            ),
            C.EarlyStopping(monitor="val_macro_f1", mode="max", patience=7),
            C.ReduceLROnPlateau(patience=3),
        ],
    ).history
    (A / (name + ".json")).write_text(json.dumps(h))
    runs.append(
        dict(
            name=name,
            units=units,
            embedding=dim,
            dropout=drop,
            lr=lr,
            batch=batch,
            max_epochs=epochs,
            epochs=len(h["loss"]),
            best_epoch=int(np.argmax(h["val_macro_f1"])) + 1,
            f1=max(h["val_macro_f1"]),
        )
    )
pd.DataFrame(runs).to_csv(A / "comparison.csv", index=False)
best = max(runs, key=lambda r: r["f1"])
name = best["name"]
shutil.copy(M / (name + ".keras"), M / "selected.keras")
model = K.models.load_model(M / "selected.keras", compile=False)
t, z = split("test")
p = np.argmax(model(t, training=False), axis=1)
df[df.split == "test"].assign(predicted=[labels[i] for i in p]).to_csv(
    A / "predictions.csv", index=False
)
report = classification_report(
    z, p, target_names=labels, output_dict=True, zero_division=0
)
cm = confusion_matrix(z, p)
lines = []
model.summary(print_fn=lines.append)
history = json.loads((A / (name + ".json")).read_text())
result = dict(
    version=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    seed=42,
    vocab_cap=5000,
    length=40,
    size=len(df),
    parameters=model.count_params(),
    summary="\n".join(lines),
    selected=best,
    runs=runs,
    history=history,
    matrix=cm.tolist(),
    report=report,
    labels=labels,
)
(A / "model.json").write_text(json.dumps(result, indent=2))
for metric in ["loss", "accuracy"]:
    plt.figure()
    for key in [metric, "val_" + metric]:
        plt.plot(history[key], label=key)
    plt.legend()
    plt.xlabel("Epoch (zero based)")
    plt.savefig("artifacts/graphs/" + metric + ".png")
plt.figure(figsize=(12, 10))
sns.heatmap(cm, annot=True, xticklabels=labels, yticklabels=labels, cmap="YlOrBr")
plt.tight_layout()
plt.savefig("artifacts/graphs/confusion.png")
