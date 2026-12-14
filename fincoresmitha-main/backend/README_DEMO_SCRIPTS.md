# Demo Expense Scripts - Quick Reference

## 📋 Quick Start

### Seed Demo Data
```bash
cd fincoresmitha-main/backend
.\venv\Scripts\Activate.ps1
python seed_demo_expenses.py
```

### Remove Demo Data
```bash
cd fincoresmitha-main/backend
.\venv\Scripts\Activate.ps1
python remove_demo_expenses.py
```

### Test Without Insertion
```bash
cd fincoresmitha-main/backend
.\venv\Scripts\Activate.ps1
python test_demo_scripts.py
```

---

## 📊 What Gets Created

| Property | Value |
|----------|-------|
| **Time Period** | September - November 2026 |
| **Total Records** | ~38 expenses (10-15 per month) |
| **Identifier** | All titles prefixed with `DEMO -` |
| **Categories** | Food, Transport, Shopping, Bills, Healthcare, Entertainment |
| **Amount Range** | ₹52 - ₹4,350 per expense |
| **Total Amount** | ~₹48,000 across 3 months |

---

## ⚠️ Important Notes

### ✅ Safe Operations
- Demo records clearly marked with `DEMO -` prefix
- Cleanup only removes demo records
- Genuine user expenses are never touched
- Confirmation required before any changes

### 🔒 Best Practices
1. Always backup database before testing
2. Use on development environment first
3. Remove demo data after testing
4. Don't mix demo data with production data

### 📝 Data Sufficiency
- **Minimum required**: 3 months (demo data provides this)
- **Recommended**: 6+ months for better accuracy
- **Model training**: Works with demo data but accuracy may be moderate

---

## 🔄 Complete Testing Workflow

```mermaid
graph TD
    A[Seed Demo Data] --> B[Start Backend]
    B --> C[Start Frontend]
    C --> D[Open Analytics Dashboard]
    D --> E[Train Model]
    E --> F[View Predictions]
    F --> G[Test Different Horizons]
    G --> H[Remove Demo Data]
```

**Step-by-step**:

1. **Seed**: `python seed_demo_expenses.py` ✅
2. **Backend**: `python app.py` (port 5000)
3. **Frontend**: `npm run dev` (port 5173)
4. **Dashboard**: Visit `http://localhost:5173/analytics`
5. **Train**: Click "Train Prediction Model"
6. **Predict**: Select horizon and click "Get Predictions"
7. **Cleanup**: `python remove_demo_expenses.py` 🗑️

---

## 🧪 Verification Commands

### Check Demo Record Count
```bash
python -c "from utils.db_connection import get_collection; c = get_collection('expenses'); print(f'Demo: {c.count_documents({\"title\": {\"\$regex\": \"^DEMO -\"}})}')"
```

### Check Total Expenses
```bash
python -c "from utils.db_connection import get_collection; c = get_collection('expenses'); print(f'Total: {c.count_documents({})}')"
```

### Test MongoDB Connection
```bash
python -c "from utils.db_connection import test_db_connection; print(test_db_connection()[1])"
```

---

## 🐛 Common Issues

| Problem | Solution |
|---------|----------|
| "Module not found" | Activate venv: `.\venv\Scripts\Activate.ps1` |
| "MongoDB connection failed" | Check MongoDB is running and `.env` config |
| "Demo data already exists" | Run cleanup script first |
| "Insufficient data" error | Ensure demo data was inserted successfully |
| Model won't train | Check backend logs, verify data with verification commands |

---

## 📁 Files

| File | Purpose | Safe to Run |
|------|---------|-------------|
| `seed_demo_expenses.py` | Insert demo records | ✅ Yes (with confirmation) |
| `remove_demo_expenses.py` | Delete demo records only | ✅ Yes (with confirmation) |
| `test_demo_scripts.py` | Test without DB changes | ✅ Yes (no DB changes) |
| `DEMO_DATA_GUIDE.md` | Detailed documentation | 📖 Read |

---

## 🎯 Expected Results

### After Seeding
- ✅ 38 demo expenses in database
- ✅ 3 months of data (Sep-Nov 2026)
- ✅ All categories represented
- ✅ Ready for model training

### After Training
- ✅ Model metrics displayed (MAE, RMSE, R²)
- ✅ Predictions available for 1/3/6/12 months
- ✅ Charts show historical + predicted data
- ✅ Confidence intervals visible

### After Cleanup
- ✅ 0 demo records remaining
- ✅ Genuine expenses intact
- ✅ Database clean for production

---

## 📞 Support

For detailed information, see **DEMO_DATA_GUIDE.md**

**Phase**: 4.3 - Frontend Integration  
**Status**: ✅ Production Ready
