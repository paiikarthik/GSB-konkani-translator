from sacremoses import MosesTokenizer
from sacremoses import MosesPunctNormalizer
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory


class IndicProcessor:

    def __init__(self, inference=True):

        self.tokenizer = MosesTokenizer(lang="en")
        self.normalizer = MosesPunctNormalizer(lang="en")

        self.indic_normalizer = (
            IndicNormalizerFactory().get_normalizer("kK")
        )

    def preprocess_batch(self, sentences, src_lang, tgt_lang):

        results = []

        for sentence in sentences:

            sentence = self.normalizer.normalize(sentence)

            sentence = self.tokenizer.tokenize(
                sentence,
                return_str=True,
                escape=False
            )

            results.append(
                f"{src_lang} {tgt_lang} {sentence}"
            )

        return results

    def postprocess_batch(self, sentences, lang):

        return [
            sentence.strip()
            for sentence in sentences
        ]