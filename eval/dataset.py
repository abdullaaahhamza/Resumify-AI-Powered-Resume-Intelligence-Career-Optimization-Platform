"""
Labelled evaluation set for Resumify's skill matcher.

10 synthetic resumes (fictional people) across different roles. Each one has
JD-style skills labelled by hand:
  present  - the resume clearly evidences the skill, either by name
             ("Docker") or only by description ("trained gradient-boosted
             models" -> "Machine Learning")
  absent   - the resume does not evidence the skill; many are deliberate
             near-misses ("Java" vs "JavaScript", "Go" in a resume that
             says "go-live", "Azure" in an AWS resume)
"""

RESUMES = [
    {
        "id": "data_analyst",
        "text": """Priya Raman
priya.raman@example.com | +1 (415) 555-0142 | linkedin.com/in/priyaraman
Summary
Data analyst with 3 years of experience turning messy data into decisions.
Experience
Data Analyst, Northwind Retail — Mar 2022 – Present
• Wrote SQL queries in PostgreSQL to produce weekly KPI reports for 6 regions
• Automated Excel reporting with Python and pandas, saving 8 hours a week
• Built interactive Tableau dashboards used by the sales leadership team
• Ran A/B tests on checkout changes and reported statistical significance
• Presented findings to non-technical stakeholders every sprint
Education
B.Sc. Statistics, State University — 2017 – 2021
Skills
SQL, Python, pandas, Excel, Tableau, hypothesis testing""",
        "present": ["SQL", "Python", "pandas", "Tableau", "Excel", "PostgreSQL",
                    "A/B testing", "Data visualization", "Statistics",
                    "Stakeholder communication", "Dashboard development"],
        "absent":  ["Power BI", "dbt", "Airflow", "AWS", "Snowflake", "Spark",
                    "Machine Learning", "Java", "Looker"],
    },
    {
        "id": "backend_dev",
        "text": """Marcus Lee
marcus.lee@example.com | (206) 555-0199 | linkedin.com/in/marcuslee
Summary
Backend engineer building reliable Python services.
Experience
Software Engineer, Ledgerline — Jan 2021 – Present
• Designed REST APIs with FastAPI serving 40 internal clients
• Modelled relational schemas in PostgreSQL and tuned slow queries
• Containerised services with Docker and deployed them on AWS ECS
• Added Redis caching that cut p95 latency by 35%
• Wrote unit and integration tests with pytest in a CI pipeline on GitHub Actions
Education
B.Tech Computer Science — 2016 – 2020
Skills
Python, FastAPI, PostgreSQL, Docker, AWS, Redis, Git""",
        "present": ["Python", "FastAPI", "REST APIs", "PostgreSQL", "Docker", "AWS",
                    "Redis", "Git", "Unit testing", "CI/CD", "Caching",
                    "Database design"],
        "absent":  ["Java", "Spring Boot", "Kubernetes", "GraphQL", "Kafka",
                    "Azure", "Go", "MongoDB", "React"],
    },
    {
        "id": "frontend_dev",
        "text": """Sofia Alvarez
sofia.alvarez@example.com | +34 612 555 019 | linkedin.com/in/sofiaalvarez
Summary
Frontend developer focused on accessible, fast web apps.
Experience
Frontend Developer, Brightpath — Jun 2020 – Present
• Built single-page applications in React with TypeScript
• Managed client state with Redux Toolkit and fetched data via REST
• Styled components with Tailwind CSS and responsive layouts
• Improved Lighthouse performance score from 61 to 94
• Fixed WCAG accessibility issues across 30 pages
Education
B.A. Interaction Design — 2015 – 2019
Skills
JavaScript, TypeScript, React, Redux, HTML, CSS, Tailwind, Jest""",
        "present": ["JavaScript", "TypeScript", "React", "Redux", "HTML", "CSS",
                    "Tailwind CSS", "Jest", "Web accessibility",
                    "Responsive design", "Web performance optimization"],
        "absent":  ["Java", "Angular", "Vue.js", "Next.js", "React Native",
                    "GraphQL", "Node.js", "Python", "Figma"],
    },
    {
        "id": "ml_engineer",
        "text": """Daniel Okafor
daniel.okafor@example.com | +44 7700 900123 | linkedin.com/in/danielokafor
Summary
ML engineer shipping models to production.
Experience
Machine Learning Engineer, Finlytics — Feb 2021 – Present
• Trained gradient-boosted models with XGBoost to predict loan default
• Built text classifiers with PyTorch and Hugging Face transformers
• Engineered features from 12M transaction records using Spark
• Tracked experiments and model versions in MLflow
• Served models behind a Flask API and monitored data drift
Education
M.Sc. Data Science — 2019 – 2020
Skills
Python, scikit-learn, XGBoost, PyTorch, Spark, MLflow, SQL""",
        "present": ["Python", "Machine Learning", "Deep Learning", "XGBoost",
                    "PyTorch", "scikit-learn", "Spark", "MLflow", "SQL",
                    "Natural Language Processing", "Feature engineering",
                    "Model deployment", "Flask"],
        "absent":  ["TensorFlow", "Kubernetes", "Computer Vision", "AWS SageMaker",
                    "R", "Tableau", "Java", "Reinforcement learning"],
    },
    {
        "id": "devops",
        "text": """Hana Kim
hana.kim@example.com | +82 10 5555 0123 | linkedin.com/in/hanakim
Summary
DevOps engineer automating infrastructure and releases.
Experience
DevOps Engineer, CloudNest — Apr 2020 – Present
• Provisioned AWS infrastructure as code with Terraform
• Ran production workloads on Kubernetes using Helm charts
• Built CI/CD pipelines in Jenkins and GitLab CI
• Set up monitoring and alerting with Prometheus and Grafana
• Wrote Bash and Python scripts to automate routine operations
• Coordinated go-live cutovers for 3 major releases
Education
B.Eng. Computer Engineering — 2015 – 2019
Skills
AWS, Terraform, Kubernetes, Helm, Docker, Jenkins, Linux""",
        "present": ["AWS", "Terraform", "Kubernetes", "Helm", "Docker", "Jenkins",
                    "CI/CD", "Prometheus", "Grafana", "Linux", "Bash",
                    "Infrastructure as Code", "Monitoring"],
        "absent":  ["Go", "Azure", "Ansible", "GCP", "Java", "OpenShift",
                    "Chef", "Splunk"],
    },
    {
        "id": "data_engineer",
        "text": """Lucas Martin
lucas.martin@example.com | +33 6 55 55 01 23 | linkedin.com/in/lucasmartin
Summary
Data engineer building batch and streaming pipelines.
Experience
Data Engineer, Streamly — Sep 2020 – Present
• Orchestrated ELT pipelines with Apache Airflow
• Modelled warehouse tables in Snowflake using dbt
• Processed clickstream events in real time with Kafka
• Optimised large Spark jobs, reducing runtime by 40%
• Enforced data quality checks with Great Expectations
Education
M.Sc. Computer Science — 2018 – 2020
Skills
Python, SQL, Airflow, dbt, Snowflake, Kafka, Spark""",
        "present": ["Python", "SQL", "Apache Airflow", "dbt", "Snowflake", "Kafka",
                    "Apache Spark", "ETL pipelines", "Data modeling",
                    "Stream processing", "Data quality"],
        "absent":  ["Databricks", "BigQuery", "Redshift", "Hadoop", "Scala",
                    "Tableau", "Java", "Machine Learning", "Flink"],
    },
    {
        "id": "mobile_dev",
        "text": """Aisha Bello
aisha.bello@example.com | +234 803 555 0123 | linkedin.com/in/aishabello
Summary
Mobile developer shipping cross-platform apps.
Experience
Mobile Developer, Ride9 — May 2021 – Present
• Built cross-platform apps in Flutter and Dart for iOS and Android
• Integrated Firebase authentication and push notifications
• Consumed REST APIs and cached data offline with SQLite
• Published releases to the App Store and Google Play
• Reduced app crash rate by 60% using Crashlytics reports
Education
B.Sc. Software Engineering — 2016 – 2020
Skills
Flutter, Dart, Firebase, SQLite, Git""",
        "present": ["Flutter", "Dart", "Firebase", "SQLite", "Git", "iOS",
                    "Android", "REST APIs", "Mobile app development",
                    "App store deployment"],
        "absent":  ["Swift", "Kotlin", "React Native", "Java", "Objective-C",
                    "GraphQL", "Unity", "Xamarin"],
    },
    {
        "id": "marketing_analyst",
        "text": """Emily Carter
emily.carter@example.com | (312) 555-0177 | linkedin.com/in/emilycarter
Summary
Marketing analyst who measures what drives growth.
Experience
Marketing Analyst, Peakwear — Jan 2022 – Present
• Analysed campaign performance in Google Analytics 4
• Managed paid search budgets in Google Ads with a 4.1x ROAS
• Built marketing attribution reports in Looker Studio
• Segmented customers for email campaigns in HubSpot
• Planned the go-to-market launch for a new product line
Education
B.B.A. Marketing — 2017 – 2021
Skills
Google Analytics, Google Ads, HubSpot, Excel, SEO""",
        "present": ["Google Analytics", "Google Ads", "HubSpot", "Excel", "SEO",
                    "Digital marketing", "Customer segmentation",
                    "Marketing analytics", "Email marketing", "Go-to-market strategy"],
        "absent":  ["Go", "Salesforce", "Python", "SQL", "Tableau", "Facebook Ads",
                    "Marketo", "A/B testing"],
    },
    {
        "id": "qa_engineer",
        "text": """Ravi Shah
ravi.shah@example.com | +91 98765 43210 | linkedin.com/in/ravishah
Summary
QA engineer automating end-to-end testing.
Experience
QA Automation Engineer, Shopwise — Jul 2020 – Present
• Automated browser tests with Selenium WebDriver and Java
• Wrote API tests in Postman and REST Assured
• Ran regression suites in Jenkins on every merge
• Logged and triaged defects in Jira
• Reduced manual regression time from 3 days to 4 hours
Education
B.E. Information Technology — 2015 – 2019
Skills
Selenium, Java, TestNG, Postman, Jenkins, Jira""",
        "present": ["Selenium", "Java", "TestNG", "Postman", "Jenkins", "Jira",
                    "Test automation", "API testing", "Regression testing",
                    "Bug tracking"],
        "absent":  ["JavaScript", "Cypress", "Playwright", "Python", "Appium",
                    "Performance testing", "JMeter", "Cucumber"],
    },
    {
        "id": "cloud_architect",
        "text": """Olivia Brown
olivia.brown@example.com | +61 412 555 019 | linkedin.com/in/oliviabrown
Summary
Cloud architect designing secure Azure platforms.
Experience
Cloud Architect, Meridian Health — Aug 2019 – Present
• Designed landing zones and networking on Microsoft Azure
• Deployed resources with Bicep and ARM templates
• Implemented identity with Azure Active Directory and role-based access
• Migrated 120 on-premise VMs to the cloud with minimal downtime
• Defined cost governance policies that cut spend by 22%
Education
B.Sc. Information Systems — 2012 – 2016
Skills
Azure, Bicep, ARM templates, PowerShell, networking""",
        "present": ["Azure", "Bicep", "ARM templates", "PowerShell", "Networking",
                    "Cloud migration", "Identity and access management",
                    "Infrastructure as Code", "Cloud cost optimization",
                    "Solution architecture"],
        "absent":  ["AWS", "GCP", "Terraform", "Kubernetes", "Python", "Java",
                    "Linux", "Ansible"],
    },
]
