# Admission Intelligence

Admission Intelligence is a document-processing and information-extraction project focused on university admission brochures. It combines a Streamlit application for exploring university and course information with a computational pipeline for extracting and structuring information from heterogeneous admission documents.

The project also investigates the challenges of interpreting context-dependent eligibility criteria, particularly **condition–consequence linking, contextual complexity, and abstention**.

## Project Components

### 1. Admission Information Application

A Streamlit-based application for exploring structured university admission information.

Current features include:

- **Browse Colleges:** Explore available universities.
- **Browse Courses:** Browse courses across universities.
- **Timeline:** View admission-related dates and events.
- **Find Colleges:** Discover courses using degree preferences and areas of interest.
- **Admission Info:** Explore university admission information.
- **Course Details:** View course-specific information.

The course recommendation component uses rule-based matching against course information and extracted eligibility data. Its matching score is a heuristic score, not an admission probability or a prediction of admission outcomes.

### 2. Brochure Processing Pipeline

The document-processing pipeline extracts and structures information from university admission brochures.

The pipeline includes:

- PDF ingestion and text extraction.
- Course extraction, validation, and normalization.
- Course catalog construction.
- Eligibility information extraction and course-level matching.
- Fee, date, scholarship, and contact information extraction.
- Construction of the final structured knowledge base.

The pipeline uses project-relative paths and stores its intermediate and generated outputs under `data/`.

### 3. Research and Evaluation

The research component examines how admission requirements are expressed across heterogeneous university brochures.

Its focus includes:

- Contextual complexity in admission requirements.
- Linking conditions to their corresponding consequences.
- Identifying relevant eligibility rules.
- Abstaining when the available evidence does not support a reliable extraction.
- Evaluating extraction performance alongside coverage.

The research artifacts include experiment notes, findings inventories, figures, evaluation datasets, and prototype implementations.

## Project Structure

```text
Admission-Intelligence/
│
├── app.py
├── pipeline.py
├── requirements.txt
├── .env.example
│
├── pages/
│   ├── home.py
│   ├── browse_colleges.py
│   ├── browse_courses.py
│   ├── timeline.py
│   ├── recommend.py
│   ├── admission_info.py
│   └── course_details.py
│
├── services/
│   └── college_data.py
│
├── engine/
│   └── recommendation_engine.py
│
├── extractors/
│   └── ...
│
├── builder/
│   └── ...
│
├── data/
│   └── university_metadata.json
│
├── research/
│   ├── notes/
│   ├── figures/
│   └── paper_drafts/
│
└── evaluation/
    └── patent_prototype/
```

## Getting Started

### Prerequisites

- Python
- pip

### 1. Clone the repository

```bash
git clone <repository-url>
cd Admission-Intelligence
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare the brochure data

The original university brochures and generated datasets are not distributed in this repository.

To run the processing pipeline, place the university brochure PDFs in:

```text
data/brochures/
```

Use only documents that you are permitted to process and retain.

### 5. Run the processing pipeline

From the project root:

```bash
python pipeline.py
```

The pipeline generates intermediate datasets and structured outputs under `data/`.

### 6. Launch the application

After the required datasets have been generated:

```bash
streamlit run app.py
```

The application expects structured university data under `data/final/` and the consolidated course eligibility dataset at:

```text
data/extracted/course_eligibility.json
```

These generated files are intentionally excluded from version control.

## Research and Evaluation Notes

- Extraction coverage must not be interpreted as extraction accuracy.
- Strict structural exact-match evaluation is not equivalent to semantic accuracy.
- Development-set results must be distinguished from results on independent holdout data.
- Frozen evaluation artifacts and blind holdout data must not be modified or inadvertently exposed.
- Experimental findings should be interpreted within the scope of their documented datasets and evaluation protocols.

## Data and Reproducibility

Original brochures, generated datasets, local environment files, and temporary development artifacts are excluded from version control.

The repository retains the application code, processing scripts, research documentation, and selected supporting metadata. Reproducing the full workflow requires access to the relevant source brochures and generation of the corresponding datasets.

## Limitations and Future Work

The project is an ongoing research and development effort. Further work includes improving the recovery of structured information from complex brochure layouts, strengthening condition–consequence association, evaluating extraction quality on independent documents, and improving the reliability of abstention decisions.