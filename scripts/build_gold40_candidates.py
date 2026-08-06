import json
import csv
import random
from pathlib import Path
from collections import defaultdict
from typing import Any

from finpandas.ingestion import ViFinQADataset
from finpandas.query_understanding import parse_query_intent
from finpandas.query_understanding.compound import parse_compound_intent

RANDOM_SEED = 20260806

EXCLUDED_QIDS = {
    # Dev-24 Gold
    13, 55, 60, 74, 119, 130, 146, 224,
    339, 359, 476, 524, 582, 592, 609, 616,
    650, 688, 701, 742, 760, 857, 931, 1006,
    # Dev-16 Diagnostic
    369, 385, 406, 466, 471, 481, 490, 508,
    534, 545, 686, 712, 766, 784, 920, 962
}

QUOTA = {
    "lookup": {"development": 28, "holdout": 12},
    "maximum_minimum": {"development": 16, "holdout": 8},
    "difference": {"development": 16, "holdout": 4},
    "sum_average": {"development": 16, "holdout": 4},
    "ratio_growth": {"development": 16, "holdout": 8},
    "compound": {"development": 12, "holdout": 8},
    "financial_formula": {"development": 8, "holdout": 4},
}

def classify_question(text: str, companies: dict[str, str]) -> tuple[str, str | None, list[str], list[int], str | None, bool, str | None]:
    compound = parse_compound_intent(text, companies)
    intent = parse_query_intent(text, companies)
    
    op = intent.operation.value if intent.operation else None
    tickers = intent.tickers or []
    years = [int(y) for y in (intent.periods or []) if y.isdigit()]
    scope = intent.scope.value if intent.scope else None
    
    from finpandas.query_understanding.rules import fold_text
    folded = fold_text(text)
    
    # 1. COMPOUND
    is_compound = False
    pattern = None
    
    if compound:
        is_compound = True
        pattern = f"{compound.selection.axis}_{compound.selection.operation}_{compound.target.operation}"
    else:
        # chọn/lọc một đối tượng rồi hỏi metric khác; "của doanh nghiệp/ngân hàng có ... cao nhất/thấp nhất"
        if ("doanh nghiep" in folded or "ngan hang" in folded or "cong ty" in folded or "nam co" in folded or "nhung nam" in folded or "cac nam" in folded or "vao nam" in folded or "tai nam" in folded):
            if ("cao nhat" in folded or "thap nhat" in folded or "lon nhat" in folded or "nho nhat" in folded or " tang " in folded or " giam " in folded or " duong " in folded or " am " in folded):
                if ("bao nhieu" in folded or "thi " in folded or "he so" in folded or "chiem" in folded or "nam nao" in folded or "ty so" in folded):
                    is_compound = True
        
        # “năm ngay sau năm đầu tiên ...”
        if "nam ngay sau nam dau tien" in folded:
            is_compound = True
            
        # chia nhóm theo trung vị hoặc ngưỡng rồi aggregate
        if ("trung vi" in folded or " vuot " in folded or " tren muc " in folded or " duoi muc " in folded or 
            (" lon hon " in folded and " lon hon cua " not in folded) or 
            (" nho hon " in folded and " nho hon cua " not in folded)):
            if "binh quan" in folded or "trung binh" in folded or "tong" in folded or "bao nhieu" in folded or "thay doi" in folded:
                is_compound = True
                
        # filter → count/sum/average/ratio
        if "co bao nhieu doanh nghiep" in folded or "co bao nhieu cong ty" in folded or "co bao nhieu ngan hang" in folded or "bao nhieu trong so" in folded:
            is_compound = True
            
        # Scenario adjustments
        if "kich ban" in folded or "neu chi phi" in folded or "neu doanh thu" in folded:
            is_compound = True
            
    if is_compound:
        return "compound", op, tickers, years, scope, True, pattern or "heuristic_compound"
        
    # 2. FINANCIAL FORMULA
    if op in ("roe", "roa", "profit_margin", "debt_to_equity") or "bien loi nhuan" in folded or "margin" in folded or "roa" in folded or "roe" in folded or "loi nhuan sau thue tren tong tai san" in folded or "loi nhuan sau thue tren von chu so huu" in folded or "loi nhuan gop tren" in folded or "loi nhuan rong tren" in folded or "suat sinh loi" in folded or "ty suat loi nhuan" in folded or "ty le loi nhuan" in folded:
        return "financial_formula", op, tickers, years, scope, False, None
        
    # 3. RATIO GROWTH
    if op in ("growth_rate", "ratio") or "ty trong" in folded or "ty so" in folded or "chia cho" in folded:
        return "ratio_growth", op, tickers, years, scope, False, None
        
    # 4. MAXIMUM_MINIMUM
    if op in ("maximum", "minimum", "ranking"):
        return "maximum_minimum", op, tickers, years, scope, False, None
        
    # 5. DIFFERENCE
    if op == "difference" or "cao hon bao nhieu" in folded or "thap hon bao nhieu" in folded or "chenh lech giua" in folded or "tang bao nhieu" in folded or "giam bao nhieu" in folded or "lon hon cua" in folded or "nho hon cua" in folded:
        if "chenh lech ty gia" in folded and "tang bao nhieu" not in folded and "giam bao nhieu" not in folded and "cao hon" not in folded and "thap hon" not in folded and "chenh lech giua" not in folded:
            pass # Keep looking
        else:
            return "difference", op, tickers, years, scope, False, None

    # 6. SUM_AVERAGE
    if "tinh tong cua" in folded or "tong cua cac" in folded or (" cong " in folded and " va " in folded) or ("trung binh" in folded and ("nhieu" in folded or "cac " in folded or " va " in folded)) or ("binh quan" in folded and ("nhieu" in folded or "cac " in folded or " va " in folded)):
        return "sum_average", op, tickers, years, scope, False, None
    if op in ("sum", "average"):
        if "cua cac cong ty" in folded or "cua cac ngan hang" in folded or " cua cac nam" in folded or " va " in folded:
            return "sum_average", op, tickers, years, scope, False, None
        return "lookup", op, tickers, years, scope, False, None
        
    # 7. LOOKUP
    return "lookup", op, tickers, years, scope, False, None

def get_sampling(candidates: list[dict], required_count: int, max_per_ticker: int = 3, max_per_year_ratio: float = 0.5) -> tuple[list[dict], list[dict], list[str]]:
    warnings = []
    selected = []
    
    ticker_counts = defaultdict(int)
    year_counts = defaultdict(int)
    
    # Sort for deterministic behavior before shuffle
    candidates = sorted(candidates, key=lambda x: x["question_id"])
    random.shuffle(candidates)
    
    # 1. Try to respect soft constraints
    remaining = []
    for c in candidates:
        if len(selected) >= required_count:
            remaining.append(c)
            continue
            
        tickers = c["parsed_tickers"]
        years = c["parsed_years"]
        
        can_add = True
        for t in tickers:
            if ticker_counts[t] >= max_per_ticker:
                can_add = False
                break
        
        if can_add and years:
            for y in years:
                if (year_counts[y] + 1) > (required_count * max_per_year_ratio):
                    can_add = False
                    break
                    
        if can_add:
            selected.append(c)
            for t in tickers:
                ticker_counts[t] += 1
            for y in years:
                year_counts[y] += 1
        else:
            remaining.append(c)
            
    # 2. If not enough, fill with remaining
    if len(selected) < required_count:
        warnings.append(f"Could not satisfy soft constraints. Needed {required_count}, got {len(selected)} strictly. Falling back to fill.")
        for r in remaining:
            if len(selected) >= required_count:
                break
            selected.append(r)
            for t in r["parsed_tickers"]:
                ticker_counts[t] += 1
            for y in r["parsed_years"]:
                year_counts[y] += 1
            remaining.remove(r) # It's safe since we break, but technically mutating while iterating is bad. We don't need to maintain remaining properly if we just break.
            
    # Calculate constraint violations for reporting
    for t, count in ticker_counts.items():
        if count > max_per_ticker:
            warnings.append(f"Ticker {t} appears {count} times (>{max_per_ticker})")
    
    for y, count in year_counts.items():
        if count > required_count * max_per_year_ratio:
            warnings.append(f"Year {y} appears {count} times (>{required_count * max_per_year_ratio})")

    if len(selected) < required_count:
        raise ValueError(f"Not enough candidates! Requested {required_count}, but only have {len(candidates)}")
        
    # Remaining candidates after selection
    actual_remaining = [c for c in candidates if c not in selected]
            
    return selected, actual_remaining, warnings

def main():
    random.seed(RANDOM_SEED)
    
    dataset = ViFinQADataset("data/vifinqa")
    questions = dataset.load_questions()
    
    companies = {}
    with dataset.companies_path.open("r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                companies[row[0].strip()] = row[1].strip()
            
    candidates_by_bucket = defaultdict(list)
    excluded_count = 0
    total_parsed = 0
    
    for q in questions:
        if q.id in EXCLUDED_QIDS:
            excluded_count += 1
            continue
            
        bucket, op, tickers, years, scope, is_comp, pattern = classify_question(q.text, companies)
        
        candidates_by_bucket[bucket].append({
            "question_id": q.id,
            "question": q.text,
            "split": None, # assigned later
            "proposed_bucket": bucket,
            "reviewed_bucket": None,
            "approved_for_proposed_bucket": None,
            "review_notes": None,
            "parsed_operation": op,
            "parsed_tickers": tickers,
            "parsed_years": years,
            "parsed_scope": scope,
            "is_compound": is_comp,
            "compound_pattern": pattern,
            "gold_answer": None,
            "required_documents": [],
            "required_tables": [],
            "required_metrics": [],
            "required_years": [],
            "gold_scope": None,
            "gold_row_labels": [],
            "gold_column_labels": [],
            "annotation_notes": None
        })
        total_parsed += 1

    final_records = []
    all_warnings = {}
    
    for bucket, quota in QUOTA.items():
        bucket_candidates = candidates_by_bucket[bucket]
        dev_req = quota["development"]
        holdout_req = quota["holdout"]
        
        if len(bucket_candidates) < (dev_req + holdout_req):
            if bucket not in all_warnings: all_warnings[bucket] = []
            all_warnings[bucket].append(f"Bucket {bucket} has only {len(bucket_candidates)} candidates, but needs {dev_req + holdout_req}. Taking all available.")
            dev_req = min(dev_req, int(len(bucket_candidates) * (dev_req / (dev_req + holdout_req))))
            holdout_req = len(bucket_candidates) - dev_req
            
        # Development
        dev_selected, remaining, dev_warn = get_sampling(bucket_candidates, dev_req)
        for r in dev_selected:
            r["split"] = "development"
        final_records.extend(dev_selected)
        
        # Holdout
        holdout_selected, _, holdout_warn = get_sampling(remaining, holdout_req)
        for r in holdout_selected:
            r["split"] = "holdout"
        final_records.extend(holdout_selected)
        
        if dev_warn or holdout_warn:
            all_warnings[bucket] = dev_warn + holdout_warn

    # Write outputs
    out_dir = Path("data/evaluation/gold40")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. JSONL
    jsonl_path = out_dir / "gold40_review_pool.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in final_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            
    # 2. Manifest
    manifest = {
        "random_seed": RANDOM_SEED,
        "source_question_count": len(questions),
        "excluded_qids": list(EXCLUDED_QIDS),
        "selected_question_count": len(final_records),
        "development_count": sum(1 for r in final_records if r["split"] == "development"),
        "holdout_count": sum(1 for r in final_records if r["split"] == "holdout"),
        "bucket_counts": {b: sum(1 for r in final_records if r["proposed_bucket"] == b) for b in QUOTA},
        "development_bucket_counts": {b: sum(1 for r in final_records if r["proposed_bucket"] == b and r["split"] == "development") for b in QUOTA},
        "holdout_bucket_counts": {b: sum(1 for r in final_records if r["proposed_bucket"] == b and r["split"] == "holdout") for b in QUOTA},
        "selected_qids": [r["question_id"] for r in final_records],
        "development_qids": [r["question_id"] for r in final_records if r["split"] == "development"],
        "holdout_qids": [r["question_id"] for r in final_records if r["split"] == "holdout"],
    }
    with (out_dir / "gold40_review_pool_manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        
    # 3. CSV
    csv_path = out_dir / "gold40_review_pool.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["question_id", "split", "proposed_bucket", "question", "parsed_operation", "parsed_tickers", "parsed_years", "parsed_scope", "is_compound", "compound_pattern"])
        for r in final_records:
            writer.writerow([r["question_id"], r["split"], r["proposed_bucket"], r["question"], r["parsed_operation"], r["parsed_tickers"], r["parsed_years"], r["parsed_scope"], r["is_compound"], r["compound_pattern"]])

    # 4. Report
    report = [
        "# Gold-40 Review Pool Sampling Report",
        "",
        f"- **Dataset Source**: `data/vifinqa`",
        f"- **Loader used**: `finpandas.ingestion.ViFinQADataset`",
        f"- **Total read**: {len(questions)}",
        f"- **Total excluded (Dev-24 + Dev-16)**: {excluded_count}",
        "",
        "## Candidates per Bucket (before sampling)",
    ]
    
    for b in QUOTA:
        report.append(f"- {b}: {len(candidates_by_bucket[b])}")
        
    report.extend([
        "",
        "## Selected QIDs",
        f"**Development (28)**: {manifest['development_qids']}",
        f"**Holdout (12)**: {manifest['holdout_qids']}",
        "",
        "## Distribution",
    ])
    
    ticker_dist = defaultdict(int)
    year_dist = defaultdict(int)
    compound_patterns = defaultdict(int)
    
    for r in final_records:
        for t in r["parsed_tickers"]:
            ticker_dist[t] += 1
        for y in r["parsed_years"]:
            year_dist[y] += 1
        if r["is_compound"]:
            compound_patterns[r["compound_pattern"]] += 1
            
    report.append("### Tickers")
    for t, c in sorted(ticker_dist.items(), key=lambda x: -x[1]):
        report.append(f"- {t}: {c}")
        
    report.append("### Years")
    for y, c in sorted(year_dist.items(), key=lambda x: -x[1]):
        report.append(f"- {y}: {c}")
        
    report.append("### Compound Patterns")
    for p, c in sorted(compound_patterns.items(), key=lambda x: -x[1]):
        report.append(f"- {p}: {c}")
        
    report.append("")
    report.append("## Warnings")
    if not all_warnings:
        report.append("No warnings.")
    else:
        for b, w in all_warnings.items():
            report.append(f"### {b}")
            for msg in w:
                report.append(f"- {msg}")
                
    with (out_dir / "gold40_sampling_report.md").open("w", encoding="utf-8") as f:
        f.write("\n".join(report))

if __name__ == "__main__":
    main()
