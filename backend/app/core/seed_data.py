"""Seed script to populate database with sample products and sales.

Usage (after setting up environment and DB URL):
    python -m backend.app.core.seed_data

Populates:
    - products (if empty)
    - sales (if empty) using sample CSV with 30 days of history

This enables quick testing of /forecast and /reorder endpoints.
"""
from __future__ import annotations
import csv
from pathlib import Path
from sqlalchemy.orm import Session
from .database import SessionLocal
from ..models import Product, Sale
from datetime import date

DATA_DIR = Path(__file__).resolve().parents[3] / 'data'
PRODUCTS_FILE = DATA_DIR / 'products.csv'
SALES_FILE = DATA_DIR / 'sales_sample.csv'


def load_products(session: Session):
    if session.query(Product).count() > 0:
        return
    with PRODUCTS_FILE.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            prod = Product(
                sku=row['sku'],
                name=row['name'],
                category=row.get('category'),
                current_stock=int(row['current_stock']),
                lead_time_days=int(row['lead_time_days']),
                unit_cost=float(row['unit_cost'])
            )
            session.add(prod)
    session.commit()


def load_sales(session: Session):
    if session.query(Sale).count() > 0:
        return
    # Map SKU to product id
    products = {p.sku: p.id for p in session.query(Product).all()}
    with SALES_FILE.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            sku = row['product_sku']
            if sku not in products:
                continue
            s = Sale(
                product_id=products[sku],
                sale_date=date.fromisoformat(row['sale_date']),
                quantity=int(row['quantity'])
            )
            session.add(s)
    session.commit()


def main():
    session = SessionLocal()
    try:
        load_products(session)
        load_sales(session)
        print("Seed data inserted (if tables were empty).")
    finally:
        session.close()


if __name__ == '__main__':
    main()
