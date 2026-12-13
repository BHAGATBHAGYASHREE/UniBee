"""CPU inference for UniBee's selected Keras average-pooling model and MiniLM."""
import io
import string
import zipfile

import h5py
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer


class PoolingClassifier:
    def __init__(self, path):
        with zipfile.ZipFile(path) as archive:
            vocab = archive.read("assets/layers/text_vectorization/vocabulary.txt")
            self.ids = {w: i for i, w in enumerate(vocab.decode().splitlines())}
            with h5py.File(io.BytesIO(archive.read("model.weights.h5"))) as f:
                self.embedding = f["layers/embedding/vars/0"][:]
                self.layers = [
                    tuple(f[f"layers/{layer}/vars/{i}"][:] for i in (0, 1))
                    for layer in ("dense", "dense_1")
                ]
        assert len(self.ids) == len(self.embedding)
        self.strip = str.maketrans("", "", string.punctuation)

    def __call__(self, text):
        # Keras lower_and_strip_punctuation, 40 tokens, masked padding.
        words = text.lower().translate(self.strip).split()[:40]
        ids = [self.ids.get(w, 1) for w in words]
        if not ids:
            return np.full(12, 1 / 12)
        pooled = self.embedding[ids].mean(axis=0)
        (w, b), (out, bias) = self.layers
        logits = np.maximum(pooled @ w + b, 0) @ out + bias
        probs = np.exp(logits - logits.max())
        return probs / probs.sum()


class MiniLM:
    def __init__(self):
        self.tokenizer = Tokenizer.from_file("runtime/tokenizer.json")
        self.tokenizer.no_padding()
        self.tokenizer.enable_truncation(max_length=256)
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = opts.inter_op_num_threads = 1
        opts.enable_cpu_mem_arena = False
        opts.enable_mem_pattern = False
        self.session = ort.InferenceSession("runtime/minilm.onnx", opts,
                                            providers=["CPUExecutionProvider"])

    def encode(self, texts):
        # One unpadded sequence at a time limits peak RAM during indexing.
        results = []
        for text in texts:
            tokens = self.tokenizer.encode(text)
            inputs = {"input_ids": tokens.ids, "attention_mask": tokens.attention_mask,
                      "token_type_ids": tokens.type_ids}
            feed = {key.name: np.asarray([inputs[key.name]], dtype=np.int64)
                    for key in self.session.get_inputs()}
            vector = self.session.run(None, feed)[0][0].mean(axis=0)
            results.append((vector / max(np.linalg.norm(vector), 1e-12)).tolist())
        return results
