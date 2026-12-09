# Deploy (Streamlit Community Cloud, plano gratuito)

Preparação no repositório:
- `requirements.txt`: lock exato + `-e .` (instalação editável; o pacote resolve `data/`, configs e logo a partir de `src/`).
- `.streamlit/config.toml`: tema SA gerado dos tokens (`python -m fintech_lab.shared.brand`); um teste garante que bate com `sa_tokens.json`.
- Dados: `data/` não é versionada. Na 1ª visita cada app gera os dados sintéticos (seeds fixas) com `st.cache_resource`. P1 e P3 levam segundos; P2 roda o pipeline em sequência e leva vários minutos (cerca de 8 min numa máquina local).

Simulação local (pasta limpa, venv nova com `pip install -r requirements.txt`, `streamlit run` puro): os 3 apps abriram sem dados prévios, com tema e logo, e os KPIs bateram com a execução local (P1 M02 80.6%, TPV R$ 76.08 M; P2 KPIs idênticos). Ambiente de nuvem (Linux, limite de RAM) `[TO VERIFY]` após o deploy.

Passos (feitos pela dona da conta):
1. share.streamlit.io → entrar com GitHub.
2. Create app → repositório `stephanyalves-eng/fintech-analytics-lab`, branch `main`, Python 3.12 em Advanced settings.
3. Main file path: `projects/01-payment-intelligence/app/app.py`, `projects/02-tpv-revenue-forecasting/app/app.py` ou `projects/03-experimentation-lab/app/app.py` (um app por projeto).
4. Abrir cada URL uma vez para gerar os dados; conferir tema, selo SYNTHETIC DATA e KPIs.
5. Registrar as URLs no README.
