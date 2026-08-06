from pathlib import Path
from finpandas.domain.questions import Question
from finpandas.pipeline.planned import CorpusAnswerEngine
from finpandas.ingestion import ViFinQADataset

dataset = ViFinQADataset(Path("data/vifinqa"))
engine = CorpusAnswerEngine(
    dataset=dataset,
    corpus_database=Path("data/processed/vifinqa_corpus/corpus.sqlite"),
    index_database=Path("data/indexes/vifinqa_bm25/index.sqlite")
)

q524 = Question(
    id=524,
    text=(
        "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi "
        "của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế "
        "và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?"
    )
)

q476 = Question(
    id=476,
    text=(
        "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, "
        "doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng "
        "và chi phí quản lý doanh nghiệp tăng bao nhiêu %?"
    )
)

print("Q524:")
prepared = engine.prepare(q524)
print(f"Coverage Slots: {len(prepared.coverage.slots)}")
print(f"Unresolved Slots: {prepared.links.unresolved_slot_ids}")

print("\nQ476:")
prepared2 = engine.prepare(q476)
print(f"Coverage Slots: {len(prepared2.coverage.slots)}")
print(f"Unresolved Slots: {prepared2.links.unresolved_slot_ids}")
