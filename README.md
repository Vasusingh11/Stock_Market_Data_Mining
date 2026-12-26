# 📊 Stock Market Analytics Using Data Mining

**Team:** Puru Saluja, Vasu Singh  
**Course:** Data Mining  
**Status:** ✅ COMPLETE AND VERIFIED  
**Last Updated:** December 2, 2025

---

## 🚀 Quick Start (3 Commands)

```bash
pip install -r requirements.txt    # Install dependencies
python test_fixes.py               # Verify setup (5/5 tests)
python master_pipeline.py          # Run analysis (15-30 min)
```

**Results:** Check `results/EXECUTIVE_SUMMARY.md` and visualizations in `results/visualizations/`

---

## 📚 Complete Documentation

### 👉 **[COMPLETE_PROJECT_GUIDE.md](COMPLETE_PROJECT_GUIDE.md)** ← Start Here!

**25-page comprehensive guide including:**
- ✅ Complete project overview
- ✅ All 140+ features explained
- ✅ Model performance & fixes
- ✅ Usage instructions
- ✅ Troubleshooting guide
- ✅ Technical details
- ✅ Recent fixes (overfitting, OHLC, cleanup)

---

## 🎯 What This Project Does

Analyzes **65 stocks** across **7 sectors** using **140+ features** to:

1. **Predict** price direction (best saved result: 63.3% accuracy, random forest)
2. **Find** correlated stocks (126 pairs identified)
3. **Detect** market anomalies (95,253 outliers)
4. **Cluster** stocks by behavior (4 clusters)
5. **Visualize** relationships (interactive dashboards)

---

## 📊 Key Results

| Metric | Value | Status |
|--------|-------|--------|
| **Data Quality** | 99.2/100 | ✅ Excellent |
| **Best Model Accuracy** | 63.3% (random forest, 5-fold time-series CV) | See [saved results](results/classification/classification_results.json) |
| **Test Pass Rate** | 5/5 (100%) | ✅ Perfect |
| **OHLC Violations** | 0 | ✅ Fixed |

---

## 🔧 Recent Fixes (Dec 2, 2025)

### Three Major Issues Resolved ✅

1. **OHLC Violations** - Auto-corrected (0 violations now)
2. **Column Count Warnings** - Robust handling (all symbols work)
3. **Severe Overfitting** - Regularization added (smaller, shallower models)

**All tests passing:** 5/5 ✅

---

## 📁 Project Structure (Streamlined)

```
Stock_Market_Data_Mining/
├── README.md                    # This file
├── COMPLETE_PROJECT_GUIDE.md    # 25-page complete guide
├── master_pipeline.py           # Main execution (10 steps)
├── test_fixes.py                # Test suite (5 tests)
├── requirements.txt             # Dependencies
│
├── config/                      # Configuration
│   ├── config.json
│   └── stock_universe.json
│
├── data/                        # Raw & processed data
│   ├── raw/
│   └── processed/
│
├── src/                         # Source code (12 modules)
│   ├── data/                    # Collection, cleaning, validation
│   ├── features/                # 140+ features
│   ├── models/                  # Classification & regression
│   ├── analysis/                # Correlation, clustering, outliers
│   ├── visualization/           # Interactive dashboards
│   └── utils/                   # Configuration & helpers
│
├── results/                     # All outputs
│   ├── EXECUTIVE_SUMMARY.md     # Auto-generated summary
│   ├── classification/          # Model results
│   ├── clustering/              # Stock clusters
│   ├── correlation/             # Relationships
│   ├── outliers/                # Anomalies
│   └── visualizations/          # Dashboards
│
└── docs/                        # Detailed guides
    ├── INSTALLATION.md
    └── USAGE.md
```

---

## 💻 Usage

### Run Complete Pipeline
```bash
python master_pipeline.py
```

**10 Steps (15-30 minutes):**
1. Data Collection → 2. Cleaning → 3. Feature Engineering →  
4. Correlation Analysis → 5. Outlier Detection → 6. Clustering →  
7. Classification → 8. Regression → 9. Visualization → 10. Report

### Run Tests
```bash
python test_fixes.py

# Expected: 5/5 PASSED ✅
```

### View Results
- **Summary:** `results/EXECUTIVE_SUMMARY.md`
- **Dashboards:** `results/visualizations/correlation/correlation_dashboard.html`
- **Models:** `results/classification/model_comparison.csv`

---

## 🎯 Key Features

### Data Analysis
- **65 stocks** from 7 sectors
- **96,590 observations** (2020-present)
- **99.2/100 quality score**
- **0 OHLC violations** (fixed!)

### Machine Learning
- **4 classification models** (RF, GB, XGBoost, Ensemble)
- **140+ engineered features**
- **50 selected features** (optimized)
- **63.3% accuracy** for the best model (random forest); 57.6% for the ensemble
- For reference, always predicting "up" would score 52.1% on the same days

### Analysis & Insights
- **126 correlation pairs** identified
- **4 behavioral clusters** found
- **95,253 outlier events** detected
- **Interactive visualizations** generated

---

## 👥 Team

### Puru Saluja
- Data collection & cleaning
- Feature engineering (140+ features)
- Classification & regression models
- Overfitting fixes & regularization

### Vasu Singh
- Data quality & validation
- Correlation analysis
- Clustering & outlier detection
- Visualizations & dashboards

---

## 📚 Documentation Files

1. **README.md** (this file) - Quick start
2. **[COMPLETE_PROJECT_GUIDE.md](COMPLETE_PROJECT_GUIDE.md)** - Complete guide (25 pages)
3. **docs/INSTALLATION.md** - Setup guide
4. **docs/USAGE.md** - Usage guide
5. **results/EXECUTIVE_SUMMARY.md** - Latest results

---

## 🛠️ Requirements

- Python 3.8+
- Internet connection (data download)
- 500 MB free disk space

**Dependencies:** pandas, numpy, scikit-learn, yfinance, xgboost, matplotlib, seaborn, plotly, statsmodels

---

## ✅ Verification

**All tests passing:**
```
✅ Data Collection (7/7 symbols)
✅ OHLC Validation (0 violations)
✅ Data Validator (working)
✅ Model Parameters (regularized)
✅ Feature Selection (50 features)

OVERALL: 5/5 PASSED ✅
```

---

## 🎓 Citation

```
Saluja, P., & Singh, V. (2025). Stock Market Analytics Using 
Descriptive and Predictive Data Mining. Data Mining Course Project.
```

---

## ⚠️ Disclaimer

Educational project for Data Mining course. **NOT** for real trading without:
- Thorough backtesting
- Risk management
- Professional financial advice

---

## 🚀 Quick Commands

```bash
# Setup
pip install -r requirements.txt

# Test
python test_fixes.py

# Run
python master_pipeline.py

# View Results
open results/EXECUTIVE_SUMMARY.md
open results/visualizations/correlation/correlation_dashboard.html
```

---

## 📞 Help

1. **Questions?** → [COMPLETE_PROJECT_GUIDE.md](COMPLETE_PROJECT_GUIDE.md)
2. **Setup Issues?** → docs/INSTALLATION.md
3. **Usage Help?** → docs/USAGE.md
4. **Tests Failing?** → Run `python test_fixes.py`

---

## 🏆 Status

**Project:** ✅ COMPLETE AND STREAMLINED  
**Quality:** 99.2/100  
**Best accuracy:** 63.3% (random forest)  
**Tests:** 5/5 passing  
**Files:** 22 essential (86% reduction)  
**Ready for:** Collaboration, presentation, deployment

---

**For complete documentation, see [COMPLETE_PROJECT_GUIDE.md](COMPLETE_PROJECT_GUIDE.md)**

**Team:** Puru Saluja, Vasu Singh | **Course:** Data Mining | **Year:** 2025
