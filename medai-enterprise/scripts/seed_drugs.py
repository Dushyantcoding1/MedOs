import json
import os

DRUG_DB = [
  {
    "name": "Amoxicillin", "generic_name": "Amoxicillin", "drug_class": "Antibiotic (Penicillin)",
    "dosage_forms": ["capsule", "tablet", "suspension"],
    "standard_dose": "250-500 mg every 8 hours", "max_dose": "3g/day",
    "mechanism": "Inhibits bacterial cell wall synthesis by binding to penicillin-binding proteins (PBPs).",
    "indications": ["Respiratory tract infections", "Urinary tract infections", "H. pylori eradication", "Otitis media"],
    "contraindications": ["Penicillin allergy", "Mononucleosis"],
    "side_effects": {"common": ["Diarrhea", "Nausea", "Rash"], "serious": ["Anaphylaxis", "Stevens-Johnson syndrome", "C. diff colitis"]},
    "interactions": [{"drug": "Warfarin", "severity": "Moderate", "effect": "May increase anticoagulant effect. Monitor INR closely."}],
    "pregnancy_category": "B", "half_life": "1-1.5 hours",
    "monitoring": "Signs of allergic reaction, complete course compliance"
  },
  {
    "name": "Metformin", "generic_name": "Metformin HCl", "drug_class": "Biguanide (Antidiabetic)",
    "dosage_forms": ["tablet", "extended-release tablet"],
    "standard_dose": "500-1000 mg twice daily with meals", "max_dose": "2550 mg/day",
    "mechanism": "Decreases hepatic glucose production, reduces intestinal glucose absorption, improves insulin sensitivity.",
    "indications": ["Type 2 Diabetes Mellitus", "Polycystic Ovary Syndrome (PCOS)", "Pre-diabetes prevention"],
    "contraindications": ["eGFR < 30 mL/min", "Metabolic acidosis", "Iodinated contrast dye within 48h"],
    "side_effects": {"common": ["Nausea", "Diarrhea", "Abdominal discomfort"], "serious": ["Lactic acidosis (rare)", "Vitamin B12 deficiency"]},
    "interactions": [{"drug": "Alcohol", "severity": "High", "effect": "Increases risk of lactic acidosis."}, {"drug": "Contrast media", "severity": "High", "effect": "Hold 48 hours before and after iodinated contrast."}],
    "pregnancy_category": "B", "half_life": "4-8.7 hours",
    "monitoring": "HbA1c every 3 months, renal function (eGFR), Vitamin B12 annually"
  },
  {
    "name": "Warfarin", "generic_name": "Warfarin Sodium", "drug_class": "Anticoagulant (Vitamin K Antagonist)",
    "dosage_forms": ["tablet"],
    "standard_dose": "2-10 mg once daily (INR-guided)", "max_dose": "Individualized",
    "mechanism": "Inhibits Vitamin K epoxide reductase, blocking synthesis of clotting factors II, VII, IX, X.",
    "indications": ["Atrial fibrillation", "Deep vein thrombosis", "Pulmonary embolism", "Mechanical heart valves"],
    "contraindications": ["Active major bleeding", "Pregnancy (1st and 3rd trimester)", "Recent hemorrhagic stroke"],
    "side_effects": {"common": ["Bleeding gums", "Easy bruising"], "serious": ["Major hemorrhage", "Intracranial bleeding", "Skin necrosis"]},
    "interactions": [
      {"drug": "Aspirin", "severity": "High", "effect": "Significantly increases bleeding risk. Avoid combination unless medically indicated."},
      {"drug": "Ibuprofen", "severity": "High", "effect": "NSAIDs potentiate anticoagulant effect and cause GI bleeding."},
      {"drug": "Amoxicillin", "severity": "Moderate", "effect": "Antibiotic disrupts gut flora, may increase INR."},
      {"drug": "Fluconazole", "severity": "High", "effect": "Inhibits CYP2C9, dramatically increases warfarin levels."}
    ],
    "pregnancy_category": "X", "half_life": "20-60 hours",
    "monitoring": "INR weekly until stable, then monthly. Target INR 2.0-3.0 (AF/DVT), 2.5-3.5 (mechanical valves)."
  },
  {
    "name": "Lisinopril", "generic_name": "Lisinopril", "drug_class": "ACE Inhibitor (Antihypertensive)",
    "dosage_forms": ["tablet"],
    "standard_dose": "10-40 mg once daily", "max_dose": "80 mg/day",
    "mechanism": "Inhibits angiotensin-converting enzyme (ACE), reducing angiotensin II production and aldosterone secretion.",
    "indications": ["Hypertension", "Heart failure", "Post-MI cardioprotection", "Diabetic nephropathy"],
    "contraindications": ["Pregnancy", "Bilateral renal artery stenosis", "Angioedema history", "Hyperkalemia"],
    "side_effects": {"common": ["Dry cough", "Dizziness", "Headache"], "serious": ["Angioedema", "Hyperkalemia", "Acute kidney injury"]},
    "interactions": [
      {"drug": "Potassium-sparing diuretics", "severity": "High", "effect": "Risk of severe hyperkalemia."},
      {"drug": "NSAIDs", "severity": "Moderate", "effect": "Reduces antihypertensive effect, increases renal injury risk."}
    ],
    "pregnancy_category": "D", "half_life": "12 hours",
    "monitoring": "Blood pressure, serum potassium, creatinine/eGFR at baseline and 1-2 weeks after initiation"
  },
  {
    "name": "Atorvastatin", "generic_name": "Atorvastatin Calcium", "drug_class": "Statin (HMG-CoA Reductase Inhibitor)",
    "dosage_forms": ["tablet"],
    "standard_dose": "10-80 mg once daily (evening)", "max_dose": "80 mg/day",
    "mechanism": "Competitively inhibits HMG-CoA reductase, the rate-limiting enzyme in cholesterol biosynthesis.",
    "indications": ["Hyperlipidemia", "Cardiovascular disease prevention", "Familial hypercholesterolemia"],
    "contraindications": ["Active liver disease", "Pregnancy", "Breastfeeding", "CYP3A4 strong inhibitors"],
    "side_effects": {"common": ["Myalgia", "Elevated liver enzymes", "Headache"], "serious": ["Rhabdomyolysis", "Hepatotoxicity", "Immune-mediated myopathy"]},
    "interactions": [
      {"drug": "Clarithromycin", "severity": "High", "effect": "CYP3A4 inhibition significantly increases statin levels — rhabdomyolysis risk."},
      {"drug": "Amlodipine", "severity": "Moderate", "effect": "Increases atorvastatin exposure. Max dose 40mg with amlodipine."}
    ],
    "pregnancy_category": "X", "half_life": "14 hours",
    "monitoring": "Lipid panel at 4-12 weeks, liver function tests at baseline and if symptomatic. CK if myalgia."
  },
  {
    "name": "Omeprazole", "generic_name": "Omeprazole", "drug_class": "Proton Pump Inhibitor (PPI)",
    "dosage_forms": ["capsule", "tablet", "IV injection"],
    "standard_dose": "20-40 mg once daily before meals", "max_dose": "120 mg/day (Zollinger-Ellison)",
    "mechanism": "Irreversibly inhibits H+/K+-ATPase (proton pump) in gastric parietal cells, blocking acid secretion.",
    "indications": ["GERD", "Peptic ulcer disease", "H. pylori eradication (triple therapy)", "Zollinger-Ellison syndrome"],
    "contraindications": ["Hypersensitivity to PPIs"],
    "side_effects": {"common": ["Headache", "Diarrhea", "Nausea"], "serious": ["C. difficile infection", "Hypomagnesemia", "Bone fractures (long-term)", "B12 deficiency"]},
    "interactions": [
      {"drug": "Clopidogrel", "severity": "Moderate", "effect": "Inhibits CYP2C19 activation of clopidogrel, reducing antiplatelet effect."},
      {"drug": "Methotrexate", "severity": "Moderate", "effect": "PPIs may increase methotrexate toxicity by reducing renal excretion."}
    ],
    "pregnancy_category": "C", "half_life": "0.5-1 hour (but effect lasts >24 hours)",
    "monitoring": "Magnesium levels with long-term use, B12 levels annually"
  },
  {
    "name": "Ceftriaxone", "generic_name": "Ceftriaxone Sodium", "drug_class": "Antibiotic (3rd-generation Cephalosporin)",
    "dosage_forms": ["IV injection", "IM injection"],
    "standard_dose": "1-2g once or twice daily IV/IM", "max_dose": "4g/day",
    "mechanism": "Inhibits bacterial cell wall synthesis by binding to PBPs with high affinity.",
    "indications": ["Community-acquired pneumonia", "Meningitis", "Septicemia", "Gonorrhea", "Surgical prophylaxis"],
    "contraindications": ["Cephalosporin allergy", "Hyperbilirubinemic neonates", "Premature neonates"],
    "side_effects": {"common": ["Injection site reaction", "Diarrhea", "Rash"], "serious": ["Anaphylaxis", "C. diff colitis", "Biliary sludge"]},
    "interactions": [{"drug": "Calcium-containing IV solutions", "severity": "High", "effect": "Fatal precipitate formation in neonates. Do not co-infuse."}],
    "pregnancy_category": "B", "half_life": "6-9 hours",
    "monitoring": "CBC, renal/hepatic function with prolonged use, signs of superinfection"
  },
  {
    "name": "Insulin (Regular)", "generic_name": "Insulin Human Regular", "drug_class": "Insulin (Short-acting)",
    "dosage_forms": ["subcutaneous injection", "IV infusion"],
    "standard_dose": "0.1-0.2 units/kg/dose (individualized)", "max_dose": "Individualized per blood glucose",
    "mechanism": "Binds to insulin receptor, promoting glucose uptake into cells and inhibiting hepatic glucose production.",
    "indications": ["Type 1 Diabetes", "Type 2 Diabetes (when oral agents insufficient)", "Diabetic ketoacidosis (DKA)", "Hyperkalemia"],
    "contraindications": ["Hypoglycemia"],
    "side_effects": {"common": ["Hypoglycemia", "Injection site lipohypertrophy", "Weight gain"], "serious": ["Severe hypoglycemia", "Hypokalemia (IV use)"]},
    "interactions": [
      {"drug": "Beta-blockers", "severity": "Moderate", "effect": "May mask hypoglycemic symptoms (especially tachycardia)."},
      {"drug": "Corticosteroids", "severity": "High", "effect": "Antagonize insulin effect, causing hyperglycemia. Dose adjustment required."}
    ],
    "pregnancy_category": "B", "half_life": "0.5-1 hour (subcutaneous onset 30-60 min, duration 6-8h)",
    "monitoring": "Blood glucose before meals and bedtime, HbA1c every 3 months, signs of hypoglycemia"
  },
  {
    "name": "Aspirin", "generic_name": "Acetylsalicylic Acid", "drug_class": "NSAID / Antiplatelet",
    "dosage_forms": ["tablet", "enteric-coated tablet"],
    "standard_dose": "75-100 mg once daily (antiplatelet); 500-1000 mg Q4-6H (analgesic)", "max_dose": "4g/day (analgesic)",
    "mechanism": "Irreversibly inhibits COX-1 and COX-2, reducing prostaglandin synthesis. Inhibits thromboxane A2 at low doses.",
    "indications": ["Antiplatelet therapy (post-MI, stroke prevention)", "Pain/fever", "Anti-inflammatory"],
    "contraindications": ["Active peptic ulcer", "Bleeding disorders", "Children with viral illness (Reye's syndrome)", "3rd trimester pregnancy"],
    "side_effects": {"common": ["GI upset", "Heartburn", "Tinnitus (high dose)"], "serious": ["GI hemorrhage", "Reye's syndrome (children)", "Salicylism"]},
    "interactions": [
      {"drug": "Warfarin", "severity": "High", "effect": "Significantly increases bleeding risk."},
      {"drug": "Ibuprofen", "severity": "Moderate", "effect": "Ibuprofen may competitively inhibit aspirin's antiplatelet effect."}
    ],
    "pregnancy_category": "C (D in 3rd trimester)", "half_life": "15-20 min (active metabolite salicylate: 2-3 hours)",
    "monitoring": "Signs of GI bleeding, renal function with long-term use"
  },
  {
    "name": "Amlodipine", "generic_name": "Amlodipine Besylate", "drug_class": "Calcium Channel Blocker (Dihydropyridine)",
    "dosage_forms": ["tablet"],
    "standard_dose": "5-10 mg once daily", "max_dose": "10 mg/day",
    "mechanism": "Inhibits voltage-gated L-type calcium channels in vascular smooth muscle and cardiac muscle, causing vasodilation.",
    "indications": ["Hypertension", "Chronic stable angina", "Vasospastic angina"],
    "contraindications": ["Cardiogenic shock", "Severe aortic stenosis"],
    "side_effects": {"common": ["Peripheral edema", "Flushing", "Headache", "Dizziness"], "serious": ["Severe hypotension", "Exacerbation of heart failure (rare)"]},
    "interactions": [
      {"drug": "Simvastatin", "severity": "Moderate", "effect": "Increases simvastatin exposure up to 77%. Max simvastatin 20mg with amlodipine."},
      {"drug": "CYP3A4 inhibitors (e.g. ketoconazole)", "severity": "Moderate", "effect": "Increases amlodipine levels."}
    ],
    "pregnancy_category": "C", "half_life": "30-50 hours",
    "monitoring": "Blood pressure, heart rate, edema assessment"
  }
]

os.makedirs("artifacts", exist_ok=True)
with open("artifacts/drug_db.json", "w") as f:
    json.dump(DRUG_DB, f, indent=2)

print(f"[OK] Drug database seeded: {len(DRUG_DB)} drugs -> artifacts/drug_db.json")
