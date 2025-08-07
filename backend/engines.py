import asyncio as aio
import pathlib
import easyocr
import numpy as np
import paddleocr
import pdf2image
import time
from typing import Generator, Literal

__all__: list[str] = [
    "BaseEngine",
    "PaddleocrEngine",
    "PytesseractEngine",
    "EasyocrEngine",
]

FileType = Literal["png", "jpg", "jpeg", "pdf"]


class BaseEngine:

    def __init__(
        self,
        ocr_id: str,
        file: bytes,
        file_name: str,
        file_type: FileType,
    ) -> None:
        self._ocr_id = ocr_id
        self._file = file
        self._file_name = file_name
        self._file_type = file_type
        self._t0 = None
        self._t1 = None
        self._score = None
        self._texts = None
        self._exception = None

    def started(
        self,
    ) -> bool:
        return self._t0 is not None

    def finished(
        self,
    ) -> bool:
        return self._t1 is not None

    def run(
        self,
    ) -> None:
        raise NotImplementedError

    async def ocr(
        self,
    ) -> None:
        if self.started():
            return
        await aio.to_thread(self.run)

    def __await__(
        self,
    ) -> Generator[None, None, None]:
        yield from aio.create_task(self.ocr())

    @property
    def ocr_id(
        self,
    ) -> str:
        return self._ocr_id

    @property
    def file(
        self,
    ) -> bytes:
        return self._file

    @property
    def file_name(
        self,
    ) -> str:
        return self._file_name

    @property
    def file_type(
        self,
    ) -> FileType:
        return self._file_type

    @property
    def t0(
        self,
    ) -> float | None:
        return self._t0

    @property
    def t1(
        self,
    ) -> float | None:
        return self._t1

    @property
    def score(
        self,
    ) -> float | None:
        return self._score

    @property
    def texts(
        self,
    ) -> list[str] | None:
        return self._texts

    @property
    def exception(
        self,
    ) -> Exception | None:
        return self._exception


class PaddleocrEngine(BaseEngine):

    def run(
        self,
    ) -> None:
        self._t0 = time.time()
        try:
            path = f"./tmp/{self._ocr_id}.{self._file_type}"
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, mode="wb") as f:
                f.write(self._file)
            texts = []
            numerator = denominator = 0.0
            ocr = paddleocr.PaddleOCR(
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
            )
            for data in ocr.predict_iter(path):
                texts.extend(data["rec_texts"])
                denominator += sum(len(text) for text in data["rec_texts"])
                numerator += sum(
                    score * len(text)
                    for score, text in zip(
                        data["rec_scores"],
                        data["rec_texts"],
                    )
                )
            self._score = 0.0 if 0.0 == denominator else numerator / denominator
            self._texts = texts
        except Exception as e:
            self._exception = e
        self._t1 = time.time()


class PytesseractEngine(BaseEngine):

    def run(
        self,
    ) -> None:
        pass


class EasyocrEngine(BaseEngine):

    def run(
        self,
    ) -> None:
        self._t0 = time.time()
        try:
            path = f"./tmp/{self._ocr_id}.{self._file_type}"
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, mode="wb") as f:
                f.write(self._file)
            images = []
            images.extend(
                map(np.array, pdf2image.convert_from_path(path))
                if "pdf" == self._file_type
                else [path]
            )
            texts = []
            numerator = denominator = 0.0
            reader = easyocr.Reader(["ch_sim", "en"])
            for image in images:
                data = reader.readtext(image)
                texts.extend(row[1] for row in data)
                denominator += sum(len(row[1]) for row in data)
                numerator += sum(row[2] * len(row[1]) for row in data)
            self._score = 0.0 if 0.0 == denominator else numerator / denominator
            self._texts = texts
        except Exception as e:
            self._exception = e
        self._t1 = time.time()
