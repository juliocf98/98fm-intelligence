import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import base64

st.set_page_config(
    page_title="98FM Intelligence",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── DADOS FIXOS (pesquisa 98FM abril/2025) ──
NOSTALGIA_MAP = {
    "18 a 24 anos": {
        "nasceu": "2002 a 2008", "adolescencia": "2016 a 2024",
        "nostalgia": "TikTok, funk e pop recente", "audiencia_pct": 13.72,
        "referencias": ["Levitating","Drivers License","As It Was","Blinding Lights","Stay","Flowers"]
    },
    "20 a 29 anos": {
        "nasceu": "1997 a 2006", "adolescencia": "2012 a 2024",
        "nostalgia": "Anos 2010 e pop atual", "audiencia_pct": 25.0,
        "referencias": ["Poker Face","Don't Stop The Music","Uptown Funk","Party Rock Anthem","Firework"]
    },
    "30 a 39 anos": {
        "nasceu": "1987 a 1996", "adolescencia": "2002 a 2014",
        "nostalgia": "Anos 2000 e 2010", "audiencia_pct": 18.9,
        "referencias": ["I Want It That Way","Baby One More Time","In The End","Complicated","Hey Ya!"]
    },
    "40 a 49 anos": {
        "nasceu": "1977 a 1986", "adolescencia": "1992 a 2004",
        "nostalgia": "Anos 90 e 2000", "audiencia_pct": 17.38,
        "referencias": ["It Must Have Been Love","Smells Like Teen Spirit","Like A Prayer","Losing My Religion"]
    },
    "50 a 59 anos": {
        "nasceu": "1967 a 1976", "adolescencia": "1982 a 1994",
        "nostalgia": "Final dos 80 e anos 90", "audiencia_pct": 13.72,
        "referencias": ["Livin' On A Prayer","With Or Without You","Sweet Child O' Mine","Under The Bridge"]
    },
    "Acima de 60 anos": {
        "nasceu": "antes de 1966", "adolescencia": "antes de 1982",
        "nostalgia": "Anos 70 e 80", "audiencia_pct": 11.28,
        "referencias": ["Dancing Queen","Stayin' Alive","Another One Bites The Dust","Every Breath You Take","Take On Me"]
    }
}

AUDIENCE_DIST = {
    "20 a 29": 25.0, "30 a 39": 18.9, "40 a 49": 17.38,
    "Ate 19": 13.72, "50 a 59": 13.72, "Acima 70": 6.71, "60 a 69": 4.57
}

REPERTORIO_IDEAL = {
    "Atuais (2020+)": 20, "Anos 2010": 25, "Anos 2000": 20,
    "Anos 90": 20, "Anos 70/80": 15
}

FONTES_PESQUISA = [
    ("Onlineradiobox - Interativa/Jovem Pan", "https://onlineradiobox.com/br/interativafm/playlist/?cs=br.jovempan620am&played=1", "Playlist ao vivo"),
    ("Onlineradiobox - Mix FM", "https://onlineradiobox.com/br/educadora/playlist/?cs=br.mix&played=1", "Playlist ao vivo Mix FM"),
    ("Magia FM", "https://magiafm.com.br/", "Radio de referencia"),
    ("Panaticos BR (Facebook)", "https://www.facebook.com/panaticosbr", "Comunidade musical"),
    ("UK Radio Live - Capital FM", "https://ukradiolive.com/capital-fm/playlist", "Playlist Capital FM Londres"),
    ("Kiss 108 Boston", "https://kiss108.iheart.com/", "Top 40 referencia EUA"),
    ("Kworb - Charts Mundiais", "https://kworb.net/ww/", "Agregador global Spotify"),
    ("Kworb - iTunes US", "https://kworb.net/charts/itunes/us.html", "Parada iTunes EUA"),
    ("Kworb - iTunes UK", "https://kworb.net/charts/itunes/uk.html", "Parada iTunes Reino Unido"),
    ("Billboard Hot 100", "https://www.billboard.com/charts/hot-100/", "Principal parada EUA"),
    ("Big Top 40 UK", "https://www.bigtop40.com/", "Top 40 britanico"),
    ("Onlineradiobox - Energia 97", "https://onlineradiobox.com/br/energia97/playlist/", "Playlist Energia 97 SP"),
    ("Shazam Top 200 Brasil", "https://www.shazam.com/pt-br/charts/top-200/brazil", "O que o povo busca no Brasil"),
    ("Shazam Top 200 Mundial", "https://www.shazam.com/pt-br/charts/top-200/world", "O que o povo busca no mundo"),
    ("Shazam Viral Mundial", "https://www.shazam.com/pt-br/charts/viral/world", "Virais globais no Shazam"),
]

st.markdown("""
<style>
.header-98fm {
    background: linear-gradient(135deg, #cc0000 0%, #880000 100%);
    padding: 24px 30px; border-radius: 12px;
    color: white; margin-bottom: 24px;
}
.header-98fm h1 { margin: 0; font-size: 2.2em; letter-spacing: 2px; }
.header-98fm p  { margin: 4px 0 0 0; opacity: 0.85; font-size: 0.95em; }
.kpi-box { background: #111; border: 1px solid #333; border-radius: 10px;
           padding: 18px; text-align: center; color: white; }
.kpi-box .valor { font-size: 2em; font-weight: 800; color: #ffcc00; }
.kpi-box .label { font-size: 0.85em; color: #aaa; margin-top: 4px; }
.alerta-vermelho { background: #cc0000; color: white;
    padding: 12px 16px; border-radius: 8px; margin: 6px 0; font-weight: 600; }
.alerta-amarelo  { background: #ffcc00; color: #111;
    padding: 12px 16px; border-radius: 8px; margin: 6px 0; font-weight: 600; }
.alerta-verde    { background: #1a7a1a; color: white;
    padding: 12px 16px; border-radius: 8px; margin: 6px 0; font-weight: 600; }
.geracao-card { border-left: 5px solid #cc0000; background: #f9f9f9;
    padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 8px 0; }
.fonte-card { border: 1px solid #ddd; border-radius: 8px;
    padding: 12px; margin: 4px 0; background: #fafafa; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header-98fm">
    <h1>98FM INTELLIGENCE</h1>
    <p>Sistema de Curadoria Musical Inteligente &nbsp;|&nbsp; Presidente Prudente, SP</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("## Navegacao")
menu = st.sidebar.radio("", [
    "Dashboard","Analise da Grade","Mapa de Nostalgia",
    "Monitor de Charts","Fontes de Pesquisa","Alertas e Regras"
])
st.sidebar.markdown("---")
st.sidebar.markdown("**98FM Intelligence v1.0**")
st.sidebar.caption("Gratuito. Roda no navegador.\nAcesse de qualquer computador.")

if menu == "Dashboard":
    st.subheader("Visao Geral da Audiencia")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown('<div class="kpi-box"><div class="valor">61,28%</div><div class="label">Audiencia entre 20 e 49 anos</div></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="kpi-box"><div class="valor">25,0%</div><div class="label">Faixa mais forte: 20 a 29 anos</div></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="kpi-box"><div class="valor">5</div><div class="label">Geracoes ativas na audiencia</div></div>', unsafe_allow_html=True)
    with c4: st.markdown('<div class="kpi-box"><div class="valor">2005</div><div class="label">Quem tem 40 anos sente saudade de...</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    ca,cb = st.columns(2)
    with ca:
        fig_aud = px.bar(x=list(AUDIENCE_DIST.values()),y=list(AUDIENCE_DIST.keys()),orientation='h',title="Perfil Etario da Audiencia 98FM",color=list(AUDIENCE_DIST.values()),color_continuous_scale=["#ffcc00","#cc0000"],labels={"x":"% da audiencia","y":"Faixa etaria"})
        fig_aud.update_layout(plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',coloraxis_showscale=False,yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_aud,use_container_width=True)
    with cb:
        fig_rep = px.pie(values=list(REPERTORIO_IDEAL.values()),names=list(REPERTORIO_IDEAL.keys()),title="Distribuicao Ideal de Repertorio (perfil 98FM)",color_discrete_sequence=['#cc0000','#e63300','#ff6600','#ffaa00','#ffcc00'])
        fig_rep.update_traces(textposition='inside',textinfo='percent+label')
        st.plotly_chart(fig_rep,use_container_width=True)
    st.info("Faca upload do log da grade no modulo 'Analise da Grade' para ver dados reais da 98FM aqui.")

elif menu == "Analise da Grade":
    st.subheader("Analise da Programacao 98FM")
    with st.expander("Como exportar o log da sua automacao"):
        st.markdown("**RCS NexGen:** Reports > Airplay Report > CSV\n\n**Selector:** Reports > Schedule Log > Excel\n\n**Jazler:** Relatorios > Log de Execucao > CSV")
    uploaded_file = st.file_uploader("Faca upload do log de execucao da 98FM",type=["csv","xlsx","xls"])
    if uploaded_file:
        try:
            if uploaded_file.name.lower().endswith('.csv'):
                try: df = pd.read_csv(uploaded_file,encoding='utf-8')
                except:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file,encoding='latin-1',sep=';')
            else: df = pd.read_excel(uploaded_file)
            st.success(f"Arquivo carregado: {len(df):,} registros.")
            cols = df.columns.tolist()
            c1,c2,c3 = st.columns(3)
            with c1: artist_col = st.selectbox("Coluna ARTISTA",cols,key="art")
            with c2: song_col = st.selectbox("Coluna MUSICA",cols,key="song")
            with c3: date_col = st.selectbox("Coluna DATA",cols,key="date")
            if st.button("ANALISAR GRADE",type="primary",use_container_width=True):
                df2 = df.rename(columns={artist_col:'artista',song_col:'musica',date_col:'data'})
                df2['artista'] = df2['artista'].astype(str).str.strip().str.upper()
                df2['musica'] = df2['musica'].astype(str).str.strip()
                total=len(df2); n_dias=df2['data'].nunique()
                k1,k2,k3,k4=st.columns(4)
                with k1: st.metric("Total execucoes",f"{total:,}")
                with k2: st.metric("Artistas distintos",df2['artista'].nunique())
                with k3: st.metric("Musicas distintas",df2.groupby(['artista','musica']).ngroups)
                with k4: st.metric("Dias analisados",n_dias)
                st.markdown("---")
                st.subheader("Frequencia por Artista")
                artist_count=df2['artista'].value_counts(); artist_pct=(artist_count/total*100).round(2)
                fig_art=px.bar(x=artist_count.head(25).values,y=artist_count.head(25).index,orientation='h',title="Top 25 Artistas",color=artist_count.head(25).values,color_continuous_scale=["#ffcc00","#cc0000"],labels={"x":"Execucoes","y":"Artista"})
                fig_art.update_layout(yaxis={'categoryorder':'total ascending'},plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',coloraxis_showscale=False)
                st.plotly_chart(fig_art,use_container_width=True)
                top1=artist_pct.iloc[0] if len(artist_pct)>0 else 0; top5=artist_pct.head(5).sum()
                if top1>8: st.markdown(f'<div class="alerta-vermelho">ALERTA: {artist_count.index[0]} representa {top1:.1f}% da grade. Limite: 8%.</div>',unsafe_allow_html=True)
                elif top1>5: st.markdown(f'<div class="alerta-amarelo">ATENCAO: {artist_count.index[0]} com {top1:.1f}% da grade.</div>',unsafe_allow_html=True)
                else: st.markdown('<div class="alerta-verde">Concentracao por artista dentro do limite saudavel.</div>',unsafe_allow_html=True)
                if top5>30: st.markdown(f'<div class="alerta-vermelho">Top 5 artistas ocupam {top5:.1f}% da grade. Diversidade critica.</div>',unsafe_allow_html=True)
                st.subheader("Desgaste Musical")
                song_count=df2.groupby(['artista','musica']).size().reset_index(name='execucoes').sort_values('execucoes',ascending=False)
                if n_dias>0: song_count['exec_por_dia']=(song_count['execucoes']/n_dias).round(2)
                desgaste=song_count[song_count['exec_por_dia']>3.5] if 'exec_por_dia' in song_count.columns else pd.DataFrame()
                if len(desgaste)>0:
                    st.markdown(f'<div class="alerta-vermelho">{len(desgaste)} musica(s) com mais de 3,5 execucoes por dia.</div>',unsafe_allow_html=True)
                    st.dataframe(desgaste[['artista','musica','execucoes','exec_por_dia']].head(15),use_container_width=True,hide_index=True)
                else: st.markdown('<div class="alerta-verde">Nenhuma musica com execucao excessiva.</div>',unsafe_allow_html=True)
                st.subheader("Tabela Completa")
                st.dataframe(song_count,use_container_width=True,hide_index=True)
                st.download_button("Baixar analise em CSV",song_count.to_csv(index=False).encode('utf-8'),"98fm_analise_grade.csv","text/csv")
        except Exception as e: st.error(f"Erro: {e}")
    else: st.info("Aguardando upload do log de execucao.")

elif menu == "Mapa de Nostalgia":
    st.subheader("Mapa de Nostalgia por Geracao")
    st.caption("Fonte: Pesquisa de audiencia 98FM, Empresa Junior Toledo, abril 2025.")
    st.info("A memoria musical mais forte se forma entre 15 e 17 anos. Cada geracao sente saudade de um periodo diferente.")
    ger_data=[{"Geracao":f,"Audiencia (%)":d["audiencia_pct"],"Nostalgia":d["nostalgia"]} for f,d in NOSTALGIA_MAP.items()]
    fig_ger=px.bar(pd.DataFrame(ger_data),x="Geracao",y="Audiencia (%)",color="Audiencia (%)",color_continuous_scale=["#ffcc00","#cc0000"],title="Peso de cada geracao na audiencia 98FM",text="Audiencia (%)")
    fig_ger.update_traces(texttemplate='%{text:.1f}%',textposition='outside')
    fig_ger.update_layout(plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',coloraxis_showscale=False)
    st.plotly_chart(fig_ger,use_container_width=True)
    st.subheader("Detalhamento por Geracao")
    for faixa,dados in NOSTALGIA_MAP.items():
        col1,col2=st.columns([1,2])
        with col1: st.markdown(f'<div class="geracao-card"><b>{faixa}</b><br><span style="color:#888">Nasceu: {dados["nasceu"]}</span><br><span style="color:#888">Adolescencia: {dados["adolescencia"]}</span><br><b style="color:#cc0000">Nostalgia: {dados["nostalgia"]}</b><br><b>Audiencia: {dados["audiencia_pct"]}%</b></div>',unsafe_allow_html=True)
        with col2: st.info("Referencias: "+" • ".join(dados['referencias']))
    st.dataframe(pd.DataFrame([{"Faixa etaria":f,"Nasceu em":d["nasceu"],"Adolescencia":d["adolescencia"],"Nostalgia forte":d["nostalgia"],"% audiencia":f"{d['audiencia_pct']}%"} for f,d in NOSTALGIA_MAP.items()]),use_container_width=True,hide_index=True)

elif menu == "Monitor de Charts":
    st.subheader("Monitor de Charts Externos")
    tab1,tab2=st.tabs(["Spotify Brasil via API","Fontes Diretas"])
    with tab1:
        with st.expander("Como obter sua chave Spotify gratuita (5 minutos)"):
            st.markdown("1. Acesse developer.spotify.com\n2. Crie um App gratuito\n3. Copie Client ID e Client Secret\n4. Cole abaixo")
        c1,c2=st.columns(2)
        with c1: client_id=st.text_input("Client ID do Spotify",type="password")
        with c2: client_secret=st.text_input("Client Secret do Spotify",type="password")
        pl_op={"Top 50 Brasil":"37i9dQZEVXbMXbN3EUUhlg","Viral 50 Brasil":"37i9dQZEVXbMMy2roB9myp","Top 50 Global":"37i9dQZEVXbNG2KDcFcKOF","Hot Hits Brasil":"37i9dQZF1DX0FOF1IUWK1W"}
        pl_sel=st.selectbox("Qual chart?",list(pl_op.keys()))
        if st.button("Carregar Chart",type="primary"):
            if not client_id or not client_secret: st.warning("Insira suas credenciais.")
            else:
                with st.spinner("Buscando..."):
                    try:
                        cred=base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
                        tok=requests.post("https://accounts.spotify.com/api/token",headers={"Authorization":f"Basic {cred}"},data={"grant_type":"client_credentials"},timeout=10)
                        if tok.status_code!=200: st.error("Credenciais invalidas.")
                        else:
                            token=tok.json()["access_token"]
                            pl=requests.get(f"https://api.spotify.com/v1/playlists/{pl_op[pl_sel]}/tracks?limit=50",headers={"Authorization":f"Bearer {token}"},timeout=10)
                            if pl.status_code==200:
                                rows=[{"Pos":i+1,"Artista":t["track"]["artists"][0]["name"],"Musica":t["track"]["name"],"Popularidade":t["track"]["popularity"],"Lancamento":t["track"]["album"]["release_date"]} for i,t in enumerate(pl.json().get("items",[])) if t.get("track")]
                                df_ch=pd.DataFrame(rows)
                                st.success(f"{pl_sel}: {len(df_ch)} faixas!")
                                st.dataframe(df_ch,use_container_width=True,hide_index=True)
                                st.download_button("Baixar CSV",df_ch.to_csv(index=False).encode("utf-8"),"chart.csv","text/csv")
                            else: st.error("Erro ao acessar chart.")
                    except Exception as e: st.error(f"Erro: {e}")
    with tab2:
        for nome,url,desc in FONTES_PESQUISA:
            st.markdown(f'<div class="fonte-card"><b>{nome}</b><br><span style="color:#888;font-size:0.85em">{desc}</span><br><a href="{url}" target="_blank">{url}</a></div>',unsafe_allow_html=True)

elif menu == "Fontes de Pesquisa":
    st.subheader("Suas Fontes de Pesquisa Musical")
    categorias={
        "Radios Brasileiras":[("Mix FM","https://onlineradiobox.com/br/educadora/playlist/?cs=br.mix&played=1"),("Jovem Pan","https://onlineradiobox.com/br/interativafm/playlist/?cs=br.jovempan620am&played=1"),("Energia 97","https://onlineradiobox.com/br/energia97/playlist/"),("Magia FM","https://magiafm.com.br/"),("Panaticos BR","https://www.facebook.com/panaticosbr")],
        "Radios Internacionais":[("Capital FM Londres","https://ukradiolive.com/capital-fm/playlist"),("Kiss 108 Boston","https://kiss108.iheart.com/"),("Big Top 40 UK","https://www.bigtop40.com/")],
        "Paradas e Charts":[("Billboard Hot 100","https://www.billboard.com/charts/hot-100/"),("Kworb Mundial","https://kworb.net/ww/"),("Kworb iTunes US","https://kworb.net/charts/itunes/us.html"),("Kworb iTunes UK","https://kworb.net/charts/itunes/uk.html")],
        "Shazam":[("Shazam Top 200 Brasil","https://www.shazam.com/pt-br/charts/top-200/brazil"),("Shazam Top 200 Mundial","https://www.shazam.com/pt-br/charts/top-200/world"),("Shazam Viral Mundial","https://www.shazam.com/pt-br/charts/viral/world")]
    }
    for cat,links in categorias.items():
        st.subheader(cat)
        cols=st.columns(min(len(links),3))
        for i,(nome,url) in enumerate(links):
            with cols[i%3]: st.markdown(f'<div class="fonte-card"><b>{nome}</b><br><a href="{url}" target="_blank">Abrir</a></div>',unsafe_allow_html=True)
        st.markdown("")

elif menu == "Alertas e Regras":
    st.subheader("Central de Alertas e Regras de Curadoria")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### Desgaste e concentracao")
        la=st.slider("Maximo de um artista (%)",3,15,8)
        ld=st.slider("Maximo execucoes diarias por musica",1,8,4)
        lt=st.slider("Maximo top 5 artistas somados (%)",15,50,30)
    with c2:
        st.markdown("#### Equilibrio de repertorio")
        pa=st.slider("Minimo lancamentos atuais (2020+) %",5,40,20)
        pc=st.slider("Minimo classicos (antes 2000) %",5,40,20)
    st.markdown("---")
    regras=[("Artista em excesso",f"Artista com mais de {la}% da grade","Ativo"),("Musica em desgaste",f"Faixa tocando mais de {ld}x por dia","Ativo"),("Concentracao alta",f"Top 5 somam mais de {lt}%","Ativo"),("Falta lancamentos",f"Menos de {pa}% de musicas de 2020+","Ativo"),("Envelhecimento",f"Menos de {pc}% de classicos pre-2000","Ativo"),("Gap geracional","Geracao sem representacao na semana","Em desenvolvimento")]
    st.dataframe(pd.DataFrame(regras,columns=["Alerta","Criterio","Status"]),use_container_width=True,hide_index=True)
    st.markdown("---")
    st.subheader("Checklist semanal")
    for item in ["Revisar top 3 artistas da semana","Verificar musicas com mais de 4x por dia","Confirmar lancamentos dos ultimos 60 dias","Verificar anos 90 e 2000 na grade","Checar Spotify Brasil Top 50","Comparar com Mix FM e Energia 97","Checar Shazam Brasil","Revisar Kworb tendencias internacionais","Revisar musicas +6 meses sem rotacao"]:
        st.checkbox(item)

st.markdown("---")
st.caption("98FM Intelligence v1.0 | Gratuito | Streamlit + Python | Presidente Prudente, SP")