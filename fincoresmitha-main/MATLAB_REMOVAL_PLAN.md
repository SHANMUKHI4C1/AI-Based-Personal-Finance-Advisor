# MATLAB Removal Plan

This document lists all files containing MATLAB references and the exact changes needed.

---

## Configuration Files (4 files)

### 1. `backend/config.py`

**Lines to Remove:**
```python
# MATLAB Configuration (lines ~24-26)
MATLAB_AVAILABLE = os.getenv('MATLAB_AVAILABLE', 'false').lower() == 'true'
MATLAB_ENGINE_MODE = os.getenv('MATLAB_ENGINE_MODE', 'batch')  # 'engine' or 'batch'
MATLAB_PATH = os.getenv('MATLAB_PATH', '')
```

**Lines to Update in validate_config():**
```python
# Remove this warning (around line 55)
if not Config.MATLAB_AVAILABLE:
    warnings.append("MATLAB is not available - MATLAB analytics will be disabled")
```

**Optional Addition:**
```python
# Can add Python analytics config if needed
ANALYTICS_ENABLED = True  # Python-based analytics always available
```

---

### 2. `backend/.env`

**Lines to Remove:**
```ini
# MATLAB Configuration
MATLAB_AVAILABLE=false
MATLAB_ENGINE_MODE=batch
MATLAB_PATH=
```

---

### 3. `backend/.env.example`

**Lines to Remove:**
```ini
# MATLAB Configuration
# Set to true if MATLAB is installed and configured
MATLAB_AVAILABLE=false

# Options: "engine" (MATLAB Engine for Python) or "batch" (command-line execution)
MATLAB_ENGINE_MODE=batch

# Path to MATLAB executable (for batch mode)
# Windows example: C:\Program Files\MATLAB\R2023a\bin\matlab.exe
# Leave empty to use system PATH
MATLAB_PATH=
```

**Optional Addition:**
```ini
# Python Analytics Configuration
ANALYTICS_ENABLED=true  # Python-based analytics (Pandas, NumPy, Matplotlib)
```

---

### 4. `backend/app.py`

**Line to Remove (around line 60):**
```python
'matlab_available': Config.MATLAB_AVAILABLE,
```

**Replace with:**
```python
'analytics_available': True,  # Python-based analytics
```

**Full updated health check:**
```python
'features': {
    'analytics_available': True,
    'sms_enabled': Config.SMS_ENABLED,
    'rag_enabled': Config.RAG_ENABLED
}
```

---

## Frontend Files (2 files)

### 5. `frontend/src/App.jsx`

**Line 13 - Remove comment:**
```javascript
// import MatlabAnalytics from './pages/MatlabAnalytics'
```
Replace with:
```javascript
// import AnalyticsDashboard from './pages/AnalyticsDashboard'
```

**Line 72 - Update feature card:**
```javascript
<div className="bg-white p-3 rounded border">
  <span className="text-red-600">📐</span> MATLAB Analytics
</div>
```
Replace with:
```javascript
<div className="bg-white p-3 rounded border">
  <span className="text-red-600">📊</span> Python Analytics
</div>
```

**Line 111 - Update route comment:**
```javascript
<Route path="/matlab-analytics" element={<MatlabAnalytics />} />
```
Replace with:
```javascript
<Route path="/analytics" element={<AnalyticsDashboard />} />
```

---

### 6. `frontend/src/context/AppContext.jsx`

**Option A - Remove entirely (lines 14-16):**
```javascript
const [features, setFeatures] = useState({
  matlabAvailable: false,  // ← Remove this line
  smsEnabled: false,
  ragEnabled: false,
});
```

**Option B - Rename to generic:**
```javascript
const [features, setFeatures] = useState({
  analyticsAvailable: true,  // Python-based analytics
  smsEnabled: false,
  ragEnabled: false,
});
```

**Update health check (lines 35-37):**
```javascript
setFeatures({
  matlabAvailable: response.data.features.matlab_available || false,  // Remove
  smsEnabled: response.data.features.sms_enabled || false,
  ragEnabled: response.data.features.rag_enabled || false,
});
```

**Replace with:**
```javascript
setFeatures({
  analyticsAvailable: response.data.features.analytics_available || true,
  smsEnabled: response.data.features.sms_enabled || false,
  ragEnabled: response.data.features.rag_enabled || false,
});
```

---

## Folder Structure (1 directory)

### 7. Rename Directory

**Current:**
```
backend/matlab/
  ├── __init__.py
  ├── scripts/
  └── data/
```

**Rename to:**
```
backend/analytics/
  ├── __init__.py
  ├── (future Python files here)
  └── data/
```

**Commands:**
```powershell
cd "c:\Users\GSPD\OneDrive\Desktop\fincore analytics\backend"
Move-Item -Path "matlab" -Destination "analytics"
Remove-Item -Path "analytics\scripts" -Recurse  # Remove empty MATLAB scripts folder
```

---

## Documentation Files (6 files)

### 8. `README.md`

**Changes Needed:**
- Line 5-6: Update project description
- Line 32-37: Replace "MATLAB Analytics" section with "Python Analytics"
- Line 61: Change "MATLAB (Engine API or batch mode)" to "Python (Pandas, NumPy, Matplotlib)"
- Line 77: Remove "matlab/" directory reference
- Line 111: Remove "MATLAB R2021a+" from prerequisites
- Line 166-168: Replace MATLAB integration section
- Line 175-176: Change "MATLAB integration" to "Python analytics"
- Line 196-200: Remove entire "MATLAB Integration" section
- Line 215: Change "Phase 4: MATLAB Analytics" to "Phase 4: Python Analytics"
- Line 252-254: Remove MATLAB script execution references
- Line 307: Remove "MATLAB Dependency" from limitations

**New Section to Add:**
```markdown
### Python Analytics Architecture
- **Data Processing:** Pandas for data manipulation, NumPy for calculations
- **Visualization:** Matplotlib for static charts (PDF reports), Recharts for interactive frontend charts
- **Statistics:** NumPy/SciPy for statistical analysis
- **Architecture:** Flask → Pandas/NumPy → JSON → Recharts
```

---

### 9. `PROJECT_ARCHITECTURE.md`

**Major Sections to Rewrite:**
1. Technology Stack (line 35-45) - Remove MATLAB toolboxes
2. MATLAB Analytics section (lines 120-180) - Replace with Python Analytics Design
3. Integration Points (lines 350-370) - Remove MATLAB Engine/batch sections

**New Section:**
```markdown
## Python Analytics Design

### Architecture Flow

```
React → Flask API → MongoDB → Pandas/NumPy → JSON Response → Recharts
```

### Analytics Modules

1. **trend_analysis.py**
   - Moving averages (7-day, 30-day)
   - Trend line calculation
   - Month-over-month growth

2. **statistical_analysis.py**
   - Descriptive statistics
   - Category breakdown
   - Distribution analysis

3. **risk_analysis.py**
   - Expense volatility
   - Expense-to-income ratio
   - Risk scoring

4. **investment_analysis.py**
   - Age-based allocation
   - Risk-adjusted allocation
   - Diversification recommendations

5. **chart_generator.py** (Matplotlib for PDFs only)
   - Generates static images for PDF reports
   - Frontend uses Recharts for interactive charts
```

---

### 10. `DEVELOPMENT_PLAN.md`

**Phase 4 Section to Rewrite (lines 450-550):**

Replace entire "Phase 4: MATLAB Analytics Engine" with:

```markdown
## Phase 4: Python Analytics Engine

### Objectives
- Implement Python-based financial analytics
- Use Pandas for data processing
- Use NumPy for calculations
- Use Matplotlib for PDF report images
- Return JSON for Recharts visualization
- Create comprehensive analytics API

### Backend Tasks

#### Analytics Module Core
- [ ] Create `analytics/__init__.py`
- [ ] Create `analytics/analytics_service.py` - Main service
- [ ] Create `analytics/trend_analysis.py` - Spending trends
- [ ] Create `analytics/statistical_analysis.py` - Stats calculations
- [ ] Create `analytics/risk_analysis.py` - Risk metrics
- [ ] Create `analytics/investment_analysis.py` - Investment allocation
- [ ] Create `analytics/chart_generator.py` - Matplotlib charts

#### Trend Analysis
- [ ] Implement moving average calculation (Pandas)
- [ ] Implement trend line fitting (NumPy polyfit)
- [ ] Implement month-over-month growth calculation
- [ ] Create API endpoint: `GET /api/analytics/trends`

#### Statistical Analysis
- [ ] Implement descriptive statistics (Pandas describe)
- [ ] Implement category breakdown analysis
- [ ] Implement expense distribution calculation
- [ ] Create API endpoint: `GET /api/analytics/statistics`

#### Risk Analysis
- [ ] Implement expense volatility (NumPy std)
- [ ] Implement expense-to-income ratio
- [ ] Implement risk score calculation
- [ ] Create API endpoint: `GET /api/analytics/risk`

#### Investment Analysis
- [ ] Implement age-based allocation calculator
- [ ] Implement risk-adjusted allocation
- [ ] Create allocation recommendations
- [ ] Create API endpoint: `POST /api/analytics/investment`

#### Chart Generation (PDF Reports)
- [ ] Implement Matplotlib trend chart generator
- [ ] Implement Matplotlib pie chart generator
- [ ] Implement Matplotlib bar chart generator
- [ ] Return image bytes for PDF embedding

### Frontend Tasks

#### Analytics API Client
- [ ] Create `api/analyticsApi.js`
- [ ] Implement trend fetching
- [ ] Implement statistics fetching
- [ ] Implement risk analysis fetching
- [ ] Implement investment plan fetching

#### Analytics Dashboard
- [ ] Create `pages/AnalyticsDashboard.jsx`
- [ ] Display trend charts (Recharts)
- [ ] Display statistics summary
- [ ] Display risk metrics
- [ ] Display investment allocation

### Acceptance Criteria
- ✅ Python analytics calculate correctly
- ✅ All endpoints return valid JSON
- ✅ Recharts displays data beautifully
- ✅ Calculations use actual MongoDB data
- ✅ No hardcoded or fabricated results
- ✅ Error handling for empty datasets

### Testing Checklist
- [ ] Calculate trends with real expense data → Returns valid results
- [ ] Call `/api/analytics/trends` → Returns JSON
- [ ] Display in Recharts → Chart renders correctly
- [ ] Test with empty data → Returns appropriate message
```

---

### 11. `MODULE_DEPENDENCIES.md`

**Replace Phase 4 diagram (lines 64-81) with:**

```markdown
┌─────────────────────────────────────────────────────────────────┐
│                  PHASE 4: PYTHON ANALYTICS                      │
│                                                                 │
│  services/expense_service.py (provides data)                   │
│  services/income_service.py (provides data)                    │
│           │                                                     │
│           ├──→ analytics/trend_analysis.py (Pandas/NumPy)     │
│           │                                                     │
│           ├──→ analytics/statistical_analysis.py              │
│           │                                                     │
│           ├──→ analytics/risk_analysis.py                     │
│           │                                                     │
│           └──→ analytics/investment_analysis.py               │
│                   │                                             │
│                   └──→ services/analytics_service.py           │
│                           │                                     │
│                           └──→ api/analytics_routes.py ──→ app.py │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

### 12. `PHASE1_COMPLETE.md`

**Remove/Update:**
- Line 19-22: Remove matlab/ directory references
- Line 103: Remove "ML and MATLAB integration"
- Line 150-151: Remove MATLAB configuration
- Line 173: Remove MATLAB prerequisite
- Line 401: Remove MATLAB availability status
- Line 415: Update modular backend description

---

### 13. `QUICK_START.md`

**Remove:**
- MATLAB verification commands (line 354-356)

---

## Summary

**Total Files to Modify:** 13 files
- Configuration: 4 files
- Code: 3 files
- Documentation: 6 files

**Total Directories to Rename:** 1 directory
- `backend/matlab/` → `backend/analytics/`

**Estimated Time:** 1-2 hours for careful, systematic changes

---

## Recommended Approach

### Phase A: Quick Critical Updates (30 minutes)
1. Update `backend/config.py`
2. Update `backend/app.py`
3. Update `backend/.env`
4. Update `frontend/src/App.jsx`
5. Update `frontend/src/context/AppContext.jsx`
6. Rename `backend/matlab/` to `backend/analytics/`

### Phase B: Documentation Updates (30-60 minutes)
7. Update `README.md`
8. Update `PROJECT_ARCHITECTURE.md`
9. Update `DEVELOPMENT_PLAN.md`
10. Update `MODULE_DEPENDENCIES.md`
11. Update `PHASE1_COMPLETE.md`
12. Update `QUICK_START.md`
13. Update `backend/.env.example`

### Testing After Changes
1. Start backend - should start without errors
2. Check health endpoint - should return analytics_available: true
3. Start frontend - should load without MATLAB references
4. Verify no console errors

---

**Document Created:** 2026-10-09  
**Ready for:** Student approval before making changes
