from pathlib import Path
import time
import agent

data_dir = Path("data")
out_dir = data_dir / "cleaned"
out_dir.mkdir(parents=True, exist_ok=True)

targets = [
    "sellers.csv",
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "product_category_name_translation.csv",
]

for name in targets:
    src = data_dir / name
    if not src.exists():
        print(f"Skipping missing: {src}")
        continue

    target_out = out_dir / f"{src.stem}_cleaned.csv"
    if target_out.exists():
        print(f"Skipping existing: {target_out}")
        continue

    goal = (
        f"Inspect {src.as_posix()}, clean duplicate rows, standardize any date columns, "
        f"handle missing values appropriately, preserve IDs/zip codes as text so leading zeros "
        f"are not lost, print a brief summary, and export to {target_out.as_posix()}."
    )
    agent.run_agent(goal, src.as_posix(), export_path=target_out.as_posix())
    print("Pausing 65s to respect Free Tier RPM quota...")
    time.sleep(65)
    