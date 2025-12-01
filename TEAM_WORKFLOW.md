# 👥 TEAM COLLABORATION WORKFLOW
## Git Best Practices for Your Project

**Team:** Puru Saluja & Vasu Singh  
**Project:** Stock Market Analytics

---

## 🔄 DAILY WORKFLOW

### **EVERY TIME Before You Start Working:**

```powershell
# 1. Pull latest changes from GitHub
git pull origin main

# 2. Install any new dependencies
pip install -r requirements.txt

# 3. Now you're ready to work!
```

---

### **EVERY TIME After You Make Changes:**

```powershell
# 1. Check what you changed
git status

# 2. Add your changes
git add .

# 3. Commit with a clear message
git commit -m "Describe what you changed"

# 4. Pull again (in case teammate pushed)
git pull origin main

# 5. Push your changes
git push origin main
```

---

## 🚨 IF YOU GET CONFLICTS (Like You Just Had)

### **Scenario 1: Conflict During Pull**

**Error:**
```
error: Your local changes would be overwritten by merge
```

**Solution:**
```powershell
# Option A: Save your work temporarily
git stash
git pull origin main
git stash pop  # Get your work back

# Option B: Commit your work first
git add .
git commit -m "My changes"
git pull origin main
# Fix conflicts if any, then push
git push origin main
```

---

### **Scenario 2: Merge Conflicts**

**Error:**
```
CONFLICT (content): Merge conflict in file.py
```

**Solution:**
1. Open the conflicting file
2. Look for markers:
```python
<<<<<<< HEAD
Your code
=======
Friend's code
>>>>>>> branch-name
```
3. Choose which code to keep (or combine both)
4. Remove the markers
5. Save the file
6. Then:
```powershell
git add .
git commit -m "Resolved merge conflict"
git push origin main
```

---

## 💡 BEST PRACTICES

### **✅ DO:**

1. **Pull Before You Start Working**
   ```powershell
   git pull origin main
   ```

2. **Communicate with Your Teammate**
   - "I'm working on Step 5"
   - "Don't edit classification_models.py, I'm working on it"

3. **Commit Often with Clear Messages**
   ```powershell
   git commit -m "Fixed outlier detection bug"
   git commit -m "Added XGBoost model"
   git commit -m "Updated README with new instructions"
   ```

4. **Work on Different Files When Possible**
   - Person 1: Works on visualization
   - Person 2: Works on models
   - Less conflicts!

5. **Push Regularly**
   - Don't wait days to push
   - Push after each major change

---

### **❌ DON'T:**

1. **Don't Forget to Pull First**
   - Always `git pull` before starting work

2. **Don't Use Vague Commit Messages**
   - ❌ "fixes"
   - ❌ "update"
   - ✅ "Fixed date conversion bug in outlier detection"

3. **Don't Work on the Same File Simultaneously**
   - Coordinate who's editing what
   - Use comments: "# TODO: Puru - add error handling here"

4. **Don't Ignore Conflicts**
   - Resolve them properly
   - Don't just pick one version randomly

5. **Don't Push Large Data Files**
   - Use `.gitignore` for results/data folders
   - Already set up in your project

---

## 📞 COMMUNICATION CHECKLIST

Before working, tell your teammate:
- [ ] What files you're editing
- [ ] What feature you're implementing
- [ ] Approximately how long you'll work

After pushing, tell your teammate:
- [ ] "Pushed changes to X file"
- [ ] "Pull the latest changes"
- [ ] "I added Y dependency - run pip install"

---

## 🔧 COMMON COMMANDS

### **Check Status**
```powershell
git status          # What changed?
git log --oneline   # Recent commits
git diff            # See exact changes
```

### **Undo Mistakes**
```powershell
# Undo uncommitted changes to a file
git checkout -- filename.py

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard everything (CAREFUL!)
git reset --hard HEAD
```

### **Branch Workflow (Advanced - Optional)**
```powershell
# Create a feature branch
git checkout -b feature-new-model

# Work on your feature...

# Switch back to main
git checkout main

# Merge your feature
git merge feature-new-model
```

---

## 📊 YOUR CURRENT SITUATION

**What Just Happened:**
1. ✅ Vasu pushed changes to GitHub
2. ✅ You had local result files
3. ✅ Git detected a conflict
4. ✅ We stashed your local changes
5. ✅ Pulled Vasu's updates
6. ✅ Now you're synced!

**Your Local Backup:**
- Saved in: `backup_20251201_013503/`
- Contains your old results
- Can delete after verifying everything works

---

## 🎯 RECOMMENDED WORKFLOW FOR YOUR PROJECT

### **Option 1: Take Turns** (Simplest)
- Person 1 works Mon/Wed/Fri
- Person 2 works Tue/Thu/Sat
- Always pull before starting
- No conflicts!

### **Option 2: Divide Responsibilities** (Most Efficient)

**Puru focuses on:**
- Data collection & processing
- Feature engineering
- Documentation

**Vasu focuses on:**
- Model development
- Visualization
- Testing

**Shared:**
- Master pipeline coordination
- Report writing
- Final testing

### **Option 3: Branch Workflow** (Most Professional)
```powershell
# Each person creates their own branch
git checkout -b puru-features
# Work... commit... push to your branch

# When ready, merge to main
git checkout main
git merge puru-features
```

---

## 🚀 QUICK REFERENCE CARD

**Start Work:**
```powershell
git pull origin main
pip install -r requirements.txt
```

**Save Work:**
```powershell
git add .
git commit -m "Clear message"
git pull origin main  # Just in case
git push origin main
```

**Oh No, Conflict!**
```powershell
git stash           # Save your work
git pull origin main # Get latest
git stash pop       # Get your work back
# Resolve conflicts if any
git add .
git commit -m "Merged changes"
git push origin main
```

---

## 📝 COMMIT MESSAGE GUIDE

**Good Examples:**
- ✅ "Add XGBoost model to classification pipeline"
- ✅ "Fix date conversion bug in outlier detection"
- ✅ "Update README with installation instructions"
- ✅ "Improve model accuracy from 63% to 75%"

**Bad Examples:**
- ❌ "update"
- ❌ "fix"
- ❌ "changes"
- ❌ "third"

---

## 💾 .gitignore - What NOT to Push

Already configured in your project:
```
results/          # Generated outputs (large files)
data/raw/         # Downloaded data (regeneratable)
data/processed/   # Processed data (regeneratable)
*.pyc             # Python cache
__pycache__/      # Python cache
*.log             # Log files
.env              # Secret keys
```

**Only push:**
- Source code (.py files)
- Configuration (config.json)
- Documentation (.md files)
- Requirements (requirements.txt)

---

## 🎓 FOR PROJECT SUBMISSION

**What Gets Submitted:**
- GitHub repository link (code only)
- Project report (PDF)
- Presentation (if required)

**What Stays Local:**
- Data files (professor can regenerate)
- Results (professor can regenerate)
- Test runs

**Grader will:**
1. Clone your repo
2. Run `pip install -r requirements.txt`
3. Run `python master_pipeline.py`
4. See results generate fresh

---

## ✅ CURRENT STATUS

**After Today's Sync:**
- [x] Vasu's improvements pulled successfully
- [x] XGBoost dependency installed
- [x] Local backup created
- [x] Repository in sync
- [x] Ready to work together!

**Next Steps:**
1. Review Vasu's changes (read the new .md files)
2. Test the pipeline: `python master_pipeline.py`
3. Coordinate who works on what
4. Continue development!

---

## 📞 IF STUCK

**Problem:** Can't pull changes
```powershell
git stash
git pull origin main
```

**Problem:** Can't push changes
```powershell
git pull origin main  # Pull first
# Resolve conflicts
git push origin main
```

**Problem:** Accidentally committed large file
```powershell
git rm --cached path/to/large/file
git commit -m "Remove large file"
git push origin main
```

**Problem:** Want to undo everything
```powershell
git reset --hard origin/main  # CAREFUL - loses all local changes
```

---

## 🎉 YOU'RE ALL SET!

Your team is now synced and ready to collaborate effectively! 

Remember:
1. **Pull before you work**
2. **Communicate with your teammate**
3. **Commit and push regularly**
4. **Keep result files local (not in Git)**

Happy coding! 🚀👥

