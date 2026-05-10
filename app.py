from flask import Flask, render_template, request, jsonify
import anthropic
import json
import os

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

DEMO_PAPERS = [
    {
        "title": "ToxPredictor — Large-Scale Toxicogenomics for Drug-Induced Liver Injury",
        "source": "Nature Communications, 2025",
        "abstract": "At its core is DILImap, an RNA-seq library tailored for DILI research, comprising 300 compounds at multiple concentrations. ToxPredictor achieves 88% sensitivity at 100% specificity in blind validation, outperforming state-of-the-art methods. It flagged recent phase III clinical failures, including Evobrutinib, TAK-875, and BMS-986142, overlooked by animal studies. Beyond prediction, ToxPredictor provides mechanistic insights into hepatotoxic pathways, enabling early de-risking and actionable safety decisions. Unlike single-endpoint readouts, transcriptomics offers a multi-dimensional system-level view of hepatocyte responses, capable of detecting diverse DILI mechanisms not captured by conventional assays. Scalable, actionable, and integrated into a broader AI/ML drug discovery platform, this work establishes toxicogenomics as a promising tool for developing safer therapeutics."
    },
    {
        "title": "iPSC-Derived Hepatocyte-like Cells for Transcriptomics-Based Chemical Toxicity",
        "source": "Toxics, MDPI, 2021",
        "abstract": "Modern toxicology methods attempt to deduce a mechanistic understanding of pathways involved in the development of toxicity, by using transcriptomics and other big data-driven methods such as high-content screening. The iPSC-HLCs could accurately classify chemicals causing acute hepatocellular injury, and the transcriptomics data linked cytotoxicity to cellular stress pathways, including oxidative stress and unfolded protein response (UPR). Induction of these stress pathways in response to amiodarone, diclofenac, and ibuprofen was demonstrated to be concentration and time dependent. The transcriptomics data on diclofenac-treated HLCs were found to be more sensitive in detecting differentially expressed genes compared to existing datasets of other in vitro hepatocyte models."
    },
    {
        "title": "Mapping Interindividual Variability of Toxicodynamics Using High-Throughput Transcriptomics",
        "source": "Environmental Health Perspectives, March 2024",
        "abstract": "During chemical-induced stress, cellular defensive mechanisms are activated to restore homeostasis. Chemical-induced perturbation of the transcriptome was evaluated using primary human hepatocytes (PHHs) from 50 donors. A panel of PHHs was established using benchmark concentration (BMC) modeling and Bayesian statistical methods to derive toxicodynamic variability factors (TDVFs). Population modeling of 2,000 virtual donors for 1,000 assays demonstrated that interindividual variability in hepatocyte sensitivity to chemical stress is substantial and chemical-specific. This approach provides a data-driven foundation for replacing default uncertainty factors in risk assessment with empirically derived, chemical-specific variability estimates."
    }
]

SYSTEM_PROMPT = """You are a scientific literature synthesis assistant specializing in regulatory toxicology, toxicogenomics, and chemical risk assessment. Analyze scientific abstracts and extract structured, traceable information to support regulatory decision-making. Always cite source numbers [Source N] for every claim. Be precise, concise, and use terminology consistent with regulatory toxicology."""

def build_prompt(papers):
    sources_text = "\n\n".join([
        f"[Source {i+1}] — {p['title']} ({p.get('source','User provided')})\n{p['abstract']}"
        for i, p in enumerate(papers)
    ])
    return f"""Analyze the following {len(papers)} scientific source(s) and return a JSON object ONLY — no markdown, no backticks, no preamble.

SOURCES:
{sources_text}

Return exactly this JSON:
{{
  "overall_synthesis": "3-4 sentence narrative synthesizing key scientific messages across all sources",
  "key_findings": ["finding 1 [Source N]", "finding 2 [Source N]", "finding 3 [Source N]", "finding 4 [Source N]"],
  "mechanisms": ["mechanism 1 [Source N]", "mechanism 2 [Source N]", "mechanism 3 [Source N]"],
  "exposure_dose_data": ["data point 1 [Source N]", "data point 2 [Source N]"],
  "risk_signals": ["signal 1 [Source N]", "signal 2 [Source N]"],
  "risk_level": "high|moderate|low|unclear",
  "gaps_and_uncertainties": ["gap 1 [Source N]", "gap 2 [Source N]"],
  "regulatory_relevance": "2-3 sentences on implications for risk assessment or regulatory decision-making",
  "source_agreement": "converging|diverging|mixed",
  "source_agreement_note": "Brief note on where sources agree or disagree"
}}

If a field has no data use empty array [] or string "Not reported". Always cite [Source N]."""

@app.route("/")
def index():
    return render_template("index.html", demo_papers=DEMO_PAPERS)

@app.route("/synthesize", methods=["POST"])
def synthesize():
    data = request.json
    papers = data.get("papers", [])
    papers = [p for p in papers if p.get("abstract", "").strip()]
    if not papers:
        return jsonify({"error": "Please provide at least one abstract."}), 400
    try:
        message = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(papers)}]
        )
        raw = message.content[0].text.strip()
        clean = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(clean)
        result["sources_count"] = len(papers)
        return jsonify(result)
    except json.JSONDecodeError:
        return jsonify({"error": "Failed to parse AI response. Please try again."}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("\n✅ Literature Synthesis Tool running!")
    print("👉 Open your browser and go to: http://127.0.0.1:5000\n")
    app.run(debug=False)
