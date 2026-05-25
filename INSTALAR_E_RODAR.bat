@echo off
title 98FM Intelligence - Instalador
color 0C
echo.
echo  ====================================
echo   98FM INTELLIGENCE - INSTALADOR
echo  ====================================
echo.

python --version > nul 2>&1
if errorlevel 1 (
    echo  ERRO: Python nao encontrado.
    echo.
    echo  Instale o Python em: https://www.python.org/downloads/
    echo  IMPORTANTE: Marque "Add Python to PATH" na instalacao!
    echo.
    pause
    exit /b 1
)

echo  Python encontrado. Instalando dependencias...
pip install streamlit pandas plotly requests openpyxl xlrd --quiet

echo.
echo  ====================================
echo   INICIANDO O SISTEMA...
echo  ====================================
echo.
echo  Abrindo no navegador em instantes.
echo  Se nao abrir: http://localhost:8501
echo.

streamlit run app.py --server.headless false --browser.gatherUsageStats false
pause