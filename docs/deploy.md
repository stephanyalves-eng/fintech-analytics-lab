# Deploy (Streamlit Community Cloud, plano gratuito)

Preparação no repositório:
- `requirements.txt`: lock exato + `-e .` (instalação editável; o pacote resolve `data/`, configs e logo a partir de `src/`).
- `.streamlit/config.toml`: tema SA gerado dos tokens (`python -m fintech_lab.shared.brand`); um teste garante que bate com `sa_tokens.json`.
- Dados: `data/` não é versionada. Na 1ª visita P1 e P3 geram os dados sintéticos (seeds fixas, segundos) com `st.cache_resource`.
- P2 lê `projects/02-tpv-revenue-forecasting/snapshot/` (10 arquivos, cerca de 5,5 MB, derivados de dados sintéticos). Rodar o pipeline na nuvem levava minutos de CPU e fez a plataforma reduzir a CPU do app; como o disco é apagado quando o app dorme, isso se repetiria a cada despertar. Atualizar: `python -m fintech_lab.p2_forecasting.snapshot`; o CI roda `--check` após o pipeline.

Simulação local (pasta limpa, venv nova com `pip install -r requirements.txt`, `streamlit run` puro): os 3 apps abriram sem dados prévios, com tema e logo, e os KPIs bateram com a execução local (P1 M02 80.6%, TPV R$ 76.08 M; P2 KPIs idênticos). Ambiente de nuvem (Linux, limite de RAM) `[TO VERIFY]` após o deploy.

Passos (feitos pela dona da conta):
1. share.streamlit.io → entrar com GitHub.
2. Create app → repositório `stephanyalves-eng/fintech-analytics-lab`, branch `main`, Python 3.12 em Advanced settings.
3. Main file path: `projects/01-payment-intelligence/app/app.py`, `projects/02-tpv-revenue-forecasting/app/app.py` ou `projects/03-experimentation-lab/app/app.py` (um app por projeto).
4. Abrir cada URL uma vez para gerar os dados; conferir tema, selo SYNTHETIC DATA e KPIs.
5. Registrar as URLs no README.

Apps publicados (2026-12-09):
- P1: https://sa-payment-intelligence.streamlit.app/
- P2: https://sa-tpv-forecasting.streamlit.app/
- P3: https://sa-ab-testing-lab.streamlit.app/
