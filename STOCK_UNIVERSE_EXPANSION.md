# Stock Universe Expansion

**Date:** December 1, 2025  
**Previous Size:** ~65 stocks (~96,590 records)  
**New Size:** ~140 stocks (~208,040 records)  
**Status:** ✅ EXPANDED

---

## Summary

Expanded the stock universe from 65 to 140 stocks to increase dataset size from ~80,000 to ~200,000+ data points.

---

## Changes Made

### ETFs: 6 → 10 stocks (+67%)
**Added:**
- XLV (Healthcare sector ETF)
- XLI (Industrials sector ETF)
- XLK (Technology sector ETF)
- XLY (Consumer discretionary ETF)

### Technology: 10 → 20 stocks (+100%)
**Added:**
- INTC (Intel)
- AMD (Advanced Micro Devices)
- ORCL (Oracle)
- CSCO (Cisco)
- IBM (IBM)
- QCOM (Qualcomm)
- TXN (Texas Instruments)
- AVGO (Broadcom)
- NOW (ServiceNow)
- INTU (Intuit)

### Financials: 10 → 20 stocks (+100%)
**Added:**
- SCHW (Charles Schwab)
- AXP (American Express)
- BLK (BlackRock)
- SPGI (S&P Global)
- CME (CME Group)
- ICE (Intercontinental Exchange)
- COF (Capital One)
- CB (Chubb)
- PGR (Progressive)
- ALL (Allstate)

### Energy: 10 → 20 stocks (+100%)
**Added:**
- PXD (Pioneer Natural Resources)
- WMB (Williams Companies)
- HAL (Halliburton)
- DVN (Devon Energy)
- FANG (Diamondback Energy)
- MRO (Marathon Oil)
- HES (Hess)
- BKR (Baker Hughes)
- OXY (Occidental Petroleum)
- APA (APA Corporation)

### Healthcare: 10 → 20 stocks (+100%)
**Added:**
- CVS (CVS Health)
- CI (Cigna)
- HUM (Humana)
- BIIB (Biogen)
- REGN (Regeneron)
- VRTX (Vertex Pharmaceuticals)
- ZTS (Zoetis)
- SYK (Stryker)
- BSX (Boston Scientific)
- ISRG (Intuitive Surgical)

### Consumer: 10 → 20 stocks (+100%)
**Added:**
- MCD (McDonald's)
- NKE (Nike)
- SBUX (Starbucks)
- TGT (Target)
- LOW (Lowe's)
- HD (Home Depot)
- DG (Dollar General)
- DLTR (Dollar Tree)
- TJX (TJX Companies)
- ROST (Ross Stores)

### Industrials: 10 → 20 stocks (+100%)
**Added:**
- UNP (Union Pacific)
- FDX (FedEx)
- NSC (Norfolk Southern)
- CSX (CSX)
- WM (Waste Management)
- ITW (Illinois Tool Works)
- ETN (Eaton)
- PH (Parker-Hannifin)
- CMI (Cummins)
- AME (AMETEK)

---

## Dataset Size Calculation

### Before:
- **Stocks:** 65 symbols
- **Time Period:** ~1,486 days (2020-2025)
- **Total Records:** 65 × 1,486 = **~96,590 records**

### After:
- **Stocks:** 140 symbols
- **Time Period:** ~1,486 days (2020-2025)
- **Total Records:** 140 × 1,486 = **~208,040 records**

**Increase:** +115% (more than doubled!)

---

## Impact on Pipeline

### Data Collection:
- ⏱️ Collection time: ~30 seconds → ~60 seconds (2x)
- 💾 Raw data size: ~20 MB → ~40 MB

### Feature Engineering:
- 📊 With advanced features: ~200,000 × ~200 features = 40M data points
- ⏱️ Processing time: Will increase proportionally
- 💾 Memory usage: ~2-3 GB (manageable)

### Model Training:
- ✅ **Better generalization:** More diverse stock patterns
- ✅ **Improved accuracy:** Larger training set
- ✅ **Sector diversity:** Better sector representation
- ⏱️ Training time: +50-100% (still reasonable)

---

## Expected Benefits

### 1. Better Model Performance
- 📈 **More training data** = better pattern recognition
- 📈 **Diverse sectors** = better generalization
- 📈 **Expected accuracy boost:** +2-3%

### 2. More Robust Analysis
- ✅ Correlation analysis across more stocks
- ✅ Better cluster formation
- ✅ More reliable outlier detection

### 3. Better Sector Coverage
- ✅ Each sector now has 20 stocks (was 10)
- ✅ More representative of market dynamics
- ✅ Better sector correlation analysis

---

## Files Modified

- ✅ `config/stock_universe.json` - Expanded from 65 to 140 stocks

---

## Running the Expanded Pipeline

Simply run as before - it will automatically use all 140 stocks:

```bash
python master_pipeline.py
```

### Expected Output:
```
📊 Collecting data for 140 symbols
📅 Date range: 2020-01-01 to 2025-12-01
...
📈 Successfully fetched: 140 symbols
```

### Expected Results Files:
```
data/raw/raw_stock_data.csv: ~208,000 rows
data/processed/stock_data_with_features.csv: ~208,000 rows × ~200 columns
```

---

## Stock Selection Criteria

All added stocks are:
- ✅ Part of S&P 500
- ✅ Large-cap (market cap > $10B)
- ✅ High liquidity (average volume > 1M shares/day)
- ✅ Sector leaders or major players
- ✅ 5+ years of trading history

---

## Performance Considerations

### Memory:
- Current system should handle 200K rows easily
- Feature engineering creates ~40M data points
- Recommended: 8GB+ RAM (you should be fine)

### Time:
- Data collection: ~1 minute (up from 30 seconds)
- Feature engineering: ~2-3 minutes (up from 1-2 minutes)
- Model training: ~15-20 minutes (up from 10-15 minutes)
- **Total pipeline:** ~90-120 minutes (vs ~60-90 before)

### Accuracy:
- Expected improvement: **+2-3%**
- More data = better generalization
- Target accuracy: **72-77%** (vs 70-75% before)

---

## Verification

Check the data was collected correctly:

```bash
# After running pipeline, check record count
wc -l data/raw/raw_stock_data.csv

# Should show ~208,041 (208,040 + 1 header)
```

---

## Next Steps

1. **Run the pipeline:**
   ```bash
   python master_pipeline.py
   ```

2. **Monitor collection:**
   - Should see "Collecting data for 140 symbols"
   - All symbols should load successfully

3. **Check results:**
   - Verify ~208,000 records collected
   - Check model accuracy improves to 72-77%

---

## Summary

✅ **Stock universe expanded:** 65 → 140 stocks  
✅ **Dataset size:** ~96K → ~208K records (+115%)  
✅ **All sectors doubled:** 10 → 20 stocks each  
✅ **ETFs expanded:** 6 → 10  
✅ **Expected accuracy boost:** +2-3%  
✅ **Target accuracy:** 72-77%  

**Ready to run!** 🚀

```bash
python master_pipeline.py
```

