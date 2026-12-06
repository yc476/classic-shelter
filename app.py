# 김백정 — 전시 대피소 사전 배정 (스트림릿 앱)
# 이 앱은 계산하지 않는다. 노트북(김백정_통합본.ipynb)이 만든 '결과' 폴더의 CSV만 읽어서 보여 준다.
# -> 노트북과 앱의 숫자가 항상 같다. 계산을 바꾸면 노트북을 다시 돌리고 '결과' 폴더를 다시 올린다.
import os
import pandas as pd
import streamlit as st
try:
    from streamlit.components.v1 import html
except ImportError:
    html = None

RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '결과')

st.set_page_config(page_title='김백정 — 전시 대피소 사전 배정', layout='wide')
if html is not None:
    # 크롬이 이 페이지를 영어로 보고 자동 번역하면 한국어가 이상하게 바뀜 -> 번역하지 말라고 표시
    html("<script>const d = window.parent.document; d.documentElement.lang = 'ko';"
         " d.documentElement.setAttribute('translate', 'no'); d.body.classList.add('notranslate');</script>", height=0)


@st.cache_data
def load(version):
    def read(name, **kw):
        return pd.read_csv(os.path.join(RESULT, name), encoding='utf-8-sig', **kw)
    return {
        'card': read('결과_대피소_스탯카드.csv'),
        'plan': read('결과_배정표.csv'),
        'guide': read('결과_동별_안내와_취약도.csv'),
        'stage': read('결과_단계별.csv', index_col=0),
        'compare': read('결과_기존vs김백정.csv', index_col=0),
        'sens': read('결과_민감도.csv', index_col=0),
        'st_scale': read('결과_스트레스_정원축소.csv', index_col=0),
        'st_close': read('결과_스트레스_폐쇄.csv', index_col=0),
        'st_break': read('결과_스트레스_한계점.csv'),
        'st_local': read('결과_스트레스_국지폐쇄.csv', index_col=0),
        'region': read('결과_구별요약.csv', index_col=0),
        'info': read('결과_정보.csv'),
    }


data = load("2026-12-06-파괴시나리오")
card, plan, guide = data['card'], data['plan'], data['guide']
BIG_CUT = card['배정_합'].quantile(0.90)      # 배정 인원 상위 10% 경계 (현장 확인 가점)
info = dict(zip(data['info']['항목'], data['info']['값']))

STAGE_COLOR = {'여유': '#2563a6', '보통': '#2563a6', '혼잡': '#e08a00', '만석': '#c0392b'}


def rate_color(rate):
    if rate < 0.5:
        return '#c0392b'
    if rate < 0.7:
        return '#e08a00'
    return '#2563a6'



GRAY, BLUE, ORANGE, RED = '#9aa3ad', '#2563a6', '#e08a00', '#c0392b'
CSS = ('<meta charset="utf-8"><style>body{margin:0;font-family:-apple-system,"Malgun Gothic",sans-serif;color:#222;font-size:13px}'
       '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}'
       '.card{border:1px solid #e3e6ea;border-radius:10px;padding:12px 14px}.t{font-weight:600;margin-bottom:8px}'
       '.row{display:flex;align-items:center;gap:8px;margin:5px 0}.lab{width:62px;color:#555;flex:none}'
       '.bar{height:16px;border-radius:0 4px 4px 0;min-width:2px}.val{font-weight:600;white-space:nowrap}'
       '.note{color:#777;font-size:12px;margin-top:6px}.big{font-size:20px;font-weight:700}'
       '.seg{height:18px;border-right:2px solid #fff;box-sizing:border-box}.dot{display:inline-block;width:10px;height:10px;'
       'border-radius:2px;margin-right:4px}.lg{margin:0 12px 6px 0;white-space:nowrap}.donuts{display:grid;grid-template-columns:repeat(5,1fr);gap:14px 10px}.dn{text-align:center}</style>')


def show(body, height):
    if html is None:
        return
    html(CSS + body, height=height)


def num(v):
    return format(int(round(v)), ',')


def pair_cards(items):
    # items: (제목, 단위, 기존, 김백정, 설명). 막대 길이는 두 값 중 큰 쪽을 100%로
    out = ['<div class="grid">']
    for title, unit, old, new, note in items:
        top = max(old, new, 1)
        out.append('<div class="card"><div class="t">%s</div>' % title)
        for lab, v, col in [('기존 방식', old, GRAY), ('김백정', new, BLUE)]:
            out.append('<div class="row"><div class="lab">%s</div><div style="flex:1"><div class="bar" style="width:%.1f%%;background:%s"></div></div>'
                       '<div class="val">%s%s</div></div>' % (lab, 100 * v / top, col, num(v), unit))
        out.append('<div class="note">%s</div></div>' % note)
    out.append('</div>')
    return ''.join(out)


def check_list(df):
    # 현장 확인 점수가 높은 대피소를 한 줄씩. 점 = 점수, 막대 길이 = 배정 인원, 배지 = 위험 조건
    import html as _h
    top = max(df['배정_합'].max(), 1)
    o = ['<style>.cl{display:flex;align-items:center;gap:10px;padding:6px 4px;border-bottom:1px solid #eef0f3}'
         '.cl .nm{width:230px;flex:none;line-height:1.25}.cl .nm small{color:#888}.cl .sc{width:78px;flex:none;letter-spacing:1px;white-space:nowrap}'
         '.cl .bw{flex:1;display:flex;align-items:center;gap:6px;min-width:80px}.cl .bg{flex:none;width:250px;display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}'
         '.pill{font-size:11px;padding:1px 7px;border-radius:9px;white-space:nowrap;background:#eef0f3;color:#555}'
         '.pill.r{background:#fbe3e0;color:#b3261e}.pill.o{background:#fdeccf;color:#9a5b00}.hd{font-size:11px;color:#888;border-bottom:1px solid #d9dde2}</style>']
    o.append('<div class="cl hd"><div class="nm">대피소</div><div class="sc">점수</div><div class="bw">배정 인원 (명)</div><div class="bg">확인할 조건</div></div>')
    mx = max(6, int(df['현장확인점수'].max()))
    for _, r in df.iterrows():
        sc = int(r['현장확인점수'])
        col = RED if sc >= 5 else ORANGE
        dots = '<span style="color:%s">%s</span><span style="color:#d5d9de">%s</span>' % (col, '●' * sc, '●' * (mx - sc))
        parts = [p.strip() for p in str(r['약자조건']).split('·')]
        pills = []
        for p in parts:
            cls = 'r' if '없음' in p and '승강기' in p else 'o' if '모름' in p else ''
            pills.append('<span class="pill %s">%s</span>' % (cls, _h.escape(p)))
        pills.append('<span class="pill %s">%s</span>' % ('r' if '없음' in str(r['개방책임']) else '', _h.escape(str(r['개방책임']))))
        if str(r['위험등급']) == '높음':
            pills.append('<span class="pill r">주변 위험 높음</span>')
        if r['배정_합'] >= BIG_CUT:
            pills.append('<span class="pill o">배정 인원 상위 10%</span>')
        if pd.notna(r['준공']) and r['준공'] <= 1996:
            pills.append('<span class="pill o">1996년 이전 준공</span>')
        w = 100 * r['배정_합'] / top
        o.append('<div class="cl"><div class="nm">%s<br><small>%s</small></div><div class="sc" title="%d점">%s</div>'
                 '<div class="bw"><div class="bar" style="width:%.1f%%;background:%s;max-width:82%%"></div><div class="val">%s</div></div>'
                 '<div class="bg">%s</div></div>' % (_h.escape(str(r['시설명'])), _h.escape(str(r['구'])), sc, dots, w, col, num(r['배정_합']), ''.join(pills)))
    return ''.join(o)


def line_svg(title, xlabels, series, fmt=num, unit=''):
    # series: (이름, 색, 값 목록). 값이 0부터 시작하는 단일 축. 처음과 끝 값만 글자로 표시
    w, h, l, r, t, b = 360, 190, 44, 70, 14, 30
    top = max(max(v) for _, _, v in series) * 1.1 or 1
    xs = [l + i * (w - l - r) / (len(xlabels) - 1) for i in range(len(xlabels))]
    y = lambda v: t + (h - t - b) * (1 - v / top)
    o = ['<div class="card"><div class="t">%s</div><svg viewBox="0 0 %d %d" width="100%%">' % (title, w, h)]
    for k in range(4):
        gv = top * k / 3
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#eceff2"/><text x="%d" y="%.1f" font-size="10" fill="#888" text-anchor="end">%s</text>'
                 % (l, w - r, y(gv), y(gv), l - 4, y(gv) + 3, fmt(gv)))
    for i, lab in enumerate(xlabels):
        o.append('<text x="%.1f" y="%d" font-size="10" fill="#666" text-anchor="middle">%s</text>' % (xs[i], h - 14, lab))
    for name, col, vals in series:
        pts = ' '.join('%.1f,%.1f' % (xs[i], y(v)) for i, v in enumerate(vals))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2"/>' % (pts, col))
        for i, v in enumerate(vals):
            o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"><title>%s %s단계: %s%s</title></circle>' % (xs[i], y(v), col, name, i, fmt(v), unit))
        o.append('<text x="%.1f" y="%.1f" font-size="11" font-weight="600" fill="%s">%s%s</text>' % (xs[-1] + 6, y(vals[-1]) + 4, col, fmt(vals[-1]), unit))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="start">%s</text>' % (xs[0] + 2, y(vals[0]) - 7, col, fmt(vals[0])))
    o.append('</svg><div class="note">%s</div></div>' % ' · '.join('<span style="color:%s">●</span> %s' % (c, n) for n, c, _ in series))
    return ''.join(o)


def legend(items):
    st.markdown(' &nbsp; '.join('<span style="color:%s">●</span> %s' % (c, t.replace('~', '–')) for c, t in items), unsafe_allow_html=True)   # ~~가 줄 긋기로 읽혀서


def base_map(center, zoom):
    import folium
    # 한국은 이 지도가 13단계까지만 있어서 더 확대하면 13단계 그림을 키워서 보여 줌
    esri = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_%s/MapServer/tile/{z}/{y}/{x}'
    m = folium.Map(location=center, zoom_start=zoom, tiles=None)          # CartoDB는 이제 API 키가 필요해서 Esri 회색 지도
    folium.TileLayer(esri % 'Base', attr='Esri', name='바탕', max_native_zoom=13, max_zoom=18).add_to(m)
    folium.TileLayer(esri % 'Reference', attr='Esri', name='지명', overlay=True, max_native_zoom=13, max_zoom=18).add_to(m)
    # 안 보이는 탭 안에서 그려지면 지도 크기가 0일 때 시작해서 위치·확대가 틀어짐 -> 크기가 생기면 한 번 다시 맞춤
    fix = ("(function(){var m=window['%s'],c=[%f,%f],z=%d,done=false;"
           "function fit(){if(document.body.clientWidth>50&&document.body.clientHeight>50){m.invalidateSize();"
           "if(!done){m.setView(c,z,{animate:false});done=true;}}}"
           "if(window.ResizeObserver){new ResizeObserver(fit).observe(document.body);}"
           "window.addEventListener('load',function(){setTimeout(fit,50);});})();" % (m.get_name(), center[0], center[1], zoom))
    m.get_root().script.add_child(folium.Element(fix))
    return m


def dots_map(rows, lat, lon, color, radius, popup, center=(36.64, 127.49), zoom=11, height=470, outline=None):
    # rows의 각 줄을 점 하나로: 색(color), 크기(radius), 눌렀을 때 글(popup)을 함수로 받음
    try:
        import folium
        if html is None:
            raise ImportError
    except ImportError:
        st.map(rows.rename(columns={lat: 'lat', lon: 'lon'})[['lat', 'lon']])
        return
    m = base_map(list(center), zoom)
    for _, r in rows.iterrows():
        edge = outline(r) if outline else color(r)
        folium.CircleMarker([r[lat], r[lon]], radius=radius(r), color=edge, weight=2 if outline else 1, fill=True,
                            fill_color=color(r), fill_opacity=0.8, popup=folium.Popup(popup(r), max_width=300)).add_to(m)
    html(m.get_root().render(), height=height)


def draw_map(center, zoom, shelters, dong_row=None, lines=None):
    try:
        import folium
        if html is None:
            raise ImportError
    except ImportError:
        st.map(shelters.rename(columns={'위도': 'lat', '경도': 'lon'})[['lat', 'lon']])
        return
    if dong_row is not None and lines is not None and len(lines) > 0:
        # 동 중심과 배정 대피소가 한 화면에 들어오도록 가운데와 확대 단계를 직접 계산
        lats = list(lines['대피소위도']) + [dong_row['위도']]
        lons = list(lines['대피소경도']) + [dong_row['경도']]
        center = [(min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2]
        km = max((max(lats) - min(lats)) * 111, (max(lons) - min(lons)) * 89)
        zoom = 15
        for limit in [0.8, 1.6, 3.2, 6.4, 12.8]:
            if km > limit:
                zoom = zoom - 1
    m = base_map(center, zoom)
    for _, r in shelters.iterrows():
        popup = ('<b>%s</b><br>서류 %s명 → 실효 %s명 (%.0f%%)<br>배정 %s명 · %s<br>약자: %s · 새벽 개방: %s<br>'
                 '주변 위험: %s · 현장 확인 %d점' % (
                     r['시설명'], format(int(r['수용인원']), ','), format(int(r['실효_새벽']), ','), r['실효비율'] * 100,
                     format(int(r['배정_합']), ','), r['혼잡단계'], r['약자조건'], r['개방책임'], r['위험등급'], r['현장확인점수']))
        folium.CircleMarker([r['위도'], r['경도']], radius=3 + min(9, r['수용인원'] / 4000), color=rate_color(r['실효비율']),
                            fill=True, fill_opacity=0.75, popup=folium.Popup(popup, max_width=320)).add_to(m)
    if dong_row is not None:
        folium.Marker([dong_row['위도'], dong_row['경도']], icon=folium.Icon(color='purple', icon='home'),
                      popup='%s (동 중심)' % dong_row['동']).add_to(m)
        if lines is not None:
            for _, r in lines.iterrows():
                color = '#7b3fa0' if r['대상'] == '이동약자' else '#555555'
                folium.PolyLine([[dong_row['위도'], dong_row['경도']], [r['대피소위도'], r['대피소경도']]],
                                color=color, weight=1.5, opacity=0.6).add_to(m)
    html(m.get_root().render(), height=520)          # 지도 HTML을 그대로 넣음 (iframe 안에 iframe이면 지도 크기가 틀어짐)


# ------------------------------------------------------------------ 옆 메뉴
st.sidebar.title('김백정')
st.sidebar.caption('가까운 대피소가 아니라, 들어갈 수 있는 대피소로')
st.sidebar.markdown('기준: 대피소 %s · %s · 인구 %s' % (info.get('대피소', ''), info.get('동', ''), info.get('인구', '')))
st.sidebar.markdown('시나리오: %s' % info.get('시나리오', ''))
st.sidebar.markdown('결과 파일 생성일: %s' % info.get('생성일', ''))
st.sidebar.caption('숫자는 노트북(김백정_통합본.ipynb) 결과 그대로. 지도 색: 빨강 실효 50% 미만 · 주황 50~70% · 파랑 70% 이상')

tab1, tab2, tab3, tab4 = st.tabs(['대피소 지도·추천', '지역 수요·공급 분석', '기존 방식 vs 김백정', '한계점·개선점'])

# ------------------------------------------------------------------ 탭 1
with tab1:
    st.header('우리 동네 대피소 안내')
    c1, c2 = st.columns(2)
    gu_name = c1.selectbox('구', ['상당구', '서원구', '흥덕구', '청원구'])
    dong_list = list(guide.loc[guide['구'] == gu_name, '동'])
    dong_name = c2.selectbox('읍·면·동', dong_list)
    g = guide[guide['동'] == dong_name].iloc[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric('인구', format(int(g['총인구']), ','))
    m2.metric('이동약자 (75세 이상 + 장애인)', format(int(g['이동약자']), ','))
    m3.metric('걸어서 15분 밖 이동약자', format(int(g['이송지원']), ','))
    m4.metric('취약도 순위 (43개 중)', '%d위 (%.1f점)' % (g['순위'], g['취약도']))

    st.subheader('주민 안내문')
    st.code(g['안내문'], language=None)
    if g['보호자안내']:
        st.warning('이동약자는 당사자 + 보호자를 함께 등록합니다. 걸어서 15분 안에 못 가는 경우 평시에 두 사람 모두에게 미리 알립니다.')

    rows = plan[plan['동'] == dong_name]
    st.subheader('배정표')
    st.dataframe(rows[['대상', '대피소', '인원', '거리', '도보분', '상태']].reset_index(drop=True))

    keys = set(zip(rows['대피소위도'].round(6), rows['대피소경도'].round(6)))     # 이름이 같은 대피소가 있어서 좌표로 찾음
    used = card[[(round(a, 6), round(b, 6)) in keys for a, b in zip(card['위도'], card['경도'])]]
    show_all = st.checkbox('청주 대피소 239곳 전체 보기', value=False)
    if show_all:
        draw_map([36.64, 127.49], 11, card)
    else:
        draw_map([g['위도'], g['경도']], 13, used, g, rows)

# ------------------------------------------------------------------ 탭 2
with tab2:
    st.header('지역 수요·공급 분석')
    region = data['region']

    st.subheader('구별 수용률: 서류 정원 vs 실효 정원 (새벽)')
    st.caption('수용률 = 정원 ÷ 그 구 인구. 100%보다 길어도 정원이 인구보다 많다는 뜻일 뿐, 어느 동에 몰리는지는 아래 지도와 3번 탭에서 봅니다.')
    top = max(region['서류 수용률(%)'].max(), 100)
    body = ['<div class="card">']
    for gu, r in region.iterrows():
        body.append('<div class="t" style="margin-top:6px">%s <span style="font-weight:400;color:#777">인구 %s명 · 대피소 %d곳</span></div>' % (gu, num(r['총인구']), r['대피소']))
        for lab, key, col in [('서류', '서류 수용률(%)', '#c9ced4'), ('실효', '실효 수용률(%)', BLUE)]:
            body.append('<div class="row"><div class="lab">%s</div><div style="flex:1;position:relative"><div class="bar" style="width:%.1f%%;background:%s"></div>'
                        '<div style="position:absolute;left:%.1f%%;top:-3px;bottom:-3px;border-left:1px dashed #555"></div></div><div class="val">%.0f%%</div></div>'
                        % (lab, 100 * r[key] / top, col, 100 * 100 / top, r[key]))
    body.append('<div class="note">점선 = 100% (정원이 인구와 같은 지점). 실효 = 차량·집기 감점 후.</div></div>')
    show(''.join(body), 60 + 92 * len(region))
    with st.expander('구별 표 보기'):
        st.dataframe(region)

    st.subheader('43개 동 취약도: 어디가 가장 위험한가')
    st.caption('취약도 = 수요 압박 30 + 약자 비중 25 + 도보 한계 25 + 대피소 질 20 (각 항목을 43개 동 안에서 0~1로 맞춘 뒤 가중합, 100점 만점). 도넛의 색 조각이 그 항목이 점수에 얹은 만큼입니다.')
    parts = [('수요압박', '수요 압박 (기존 방식이면 못 들어가는 비율)', 0.30, BLUE), ('약자비중', '약자 비중', 0.25, '#7b3fa0'),
             ('도보한계', '도보 한계 (이동약자 중 15분 밖)', 0.25, ORANGE), ('대피소질', '대피소 질 (배정 대피소 실효 비율)', 0.20, '#3f9b8a')]
    norm = lambda col: (guide[col] - guide[col].min()) / (guide[col].max() - guide[col].min())
    comp_df = guide[['순위', '구', '동', '취약도']].copy()
    for key, _, wgt, _ in parts:
        comp_df[key] = 100 * wgt * norm(key)
    comp_df = comp_df.sort_values('순위').head(10)
    # 동마다 도넛 하나: 한 바퀴 = 100점, 색칠된 길이 = 취약도, 색 = 항목별로 얹은 점수
    circ = 2 * 3.14159265 * 40
    body = ['<div><div style="margin-bottom:8px">' + ''.join('<span class="lg"><span class="dot" style="background:%s"></span>%s</span>' % (c, n) for _, n, _, c in parts) + '</div><div class="donuts">']
    for _, r in comp_df.iterrows():
        svg = ['<svg viewBox="0 0 100 100" width="100%" style="max-width:150px"><circle cx="50" cy="50" r="40" fill="none" stroke="#eef0f3" stroke-width="16"/>']
        start = 0.0
        for k, n, _, c in parts:
            ln = r[k] / 100 * circ
            svg.append('<circle cx="50" cy="50" r="40" fill="none" stroke="%s" stroke-width="16" stroke-dasharray="%.2f %.2f" stroke-dashoffset="%.2f" '
                       'transform="rotate(-90 50 50)"><title>%s %.1f점</title></circle>' % (c, max(ln - 0.8, 0), circ, -start, n, r[k]))
            start += ln
        svg.append('<text x="50" y="56" text-anchor="middle" font-size="19" font-weight="700" fill="#222">%.1f</text></svg>' % r['취약도'])
        mark = ORANGE if r['동'].endswith(('면', '읍')) else '#444'
        body.append('<div class="dn">%s<div style="font-weight:700;color:%s">%d위 %s</div><div style="color:#777;font-size:12px">%s</div></div>'
                    % (''.join(svg), mark, r['순위'], r['동'], r['구']))
    body.append('</div><div class="note">한 바퀴 = 100점, 색칠된 만큼이 취약도. 주황 글씨 = 읍·면 (상위 6곳이 모두 읍·면). 색 조각에 마우스를 올리면 항목별 점수.</div></div>')
    show(''.join(body), 460)

    st.subheader('동별 취약도 지도')
    legend([('#f6e3b4', '취약도 40 미만'), ('#f0b35a', '40~60'), ('#e0701f', '60~80'), ('#b3261e', '80 이상')])
    big_t = guide[guide['이송지원'] >= 1000]
    st.caption('점이 클수록 이동약자가 많은 동 · 검은 테두리 = 걸어서 15분 안에 못 가는 이동약자가 1,000명 이상인 동(이송 지원 우선 대상, %d개 동이 이송 지원 인원의 %d%% 차지). 기준선 1,000명은 팀이 정한 값' % (len(big_t), round(100 * big_t['이송지원'].sum() / guide['이송지원'].sum())))
    vcolor = lambda r: '#f6e3b4' if r['취약도'] < 40 else '#f0b35a' if r['취약도'] < 60 else '#e0701f' if r['취약도'] < 80 else '#b3261e'
    dots_map(guide, '위도', '경도', vcolor, lambda r: 4 + r['이동약자'] ** 0.5 / 5,
             lambda r: '<b>%s %s</b> (%d위 · %.1f점)<br>이동약자 %s명 · 이송 지원 %s명' % (r['구'], r['동'], r['순위'], r['취약도'], num(r['이동약자']), num(r['이송지원'])),
             outline=lambda r: '#222' if r['이송지원'] >= 1000 else vcolor(r))
    with st.expander('동별 취약도 표 보기'):
        st.dataframe(guide.sort_values('순위')[['순위', '구', '동', '취약도', '수요압박', '약자비중', '도보한계', '대피소질', '이동약자', '이송지원']].reset_index(drop=True))

    st.subheader('현장 확인이 먼저 필요한 대피소')
    st.caption('가점: 승강기 없는데 약자 배정 +2 · 승강기 있는지 없는지도 모르는데 약자 배정 +1 · 새벽 개방 불확실 +2 · 배정 인원 상위 10% +2 · 1996년 이전 준공 +1 · 주변 위험 높음 +1')
    st.caption('새벽 실효 정원 기준 배정 결과에서 계산합니다. 점수 크기와 기준선은 공식 기준이 아니라 팀이 정한 값이고, 정확한 서열이 아니라 먼저 가 볼 후보 목록입니다. 근거는 노트북 3-8, 3-8-1')
    legend([('#d5d9de', '0점 (%d곳)' % int((card['현장확인점수'] == 0).sum())), ('#f0b35a', '1~2점'), ('#e0701f', '3~4점'), ('#b3261e', '5점 이상')])
    fcolor = lambda r: '#d5d9de' if r['현장확인점수'] == 0 else '#f0b35a' if r['현장확인점수'] < 3 else '#e0701f' if r['현장확인점수'] < 5 else '#b3261e'
    dots_map(card.sort_values('현장확인점수'), '위도', '경도', fcolor,
             lambda r: 2.5 if r['현장확인점수'] == 0 else 4 + min(8, r['수용인원'] / 5000),
             lambda r: '<b>%s</b> · 현장 확인 %d점<br>%s · %s<br>새벽 개방: %s · 주변 위험 %s<br>실효 %s명 · 배정 %s명' % (
                 r['시설명'], r['현장확인점수'], r['유형'], r['약자조건'], r['개방책임'], r['위험등급'], num(r['실효_새벽']), num(r['배정_합'])))
    check = card[card['현장확인점수'] >= 3].sort_values(['현장확인점수', '수용인원'], ascending=False)
    st.markdown('3점 이상 %d곳' % len(check))
    show(check_list(check), 60 + 44 * len(check))
    with st.expander('3점 이상 표 보기'):
        st.dataframe(check[['현장확인점수', '구', '시설명', '약자조건', '개방책임', '위험등급', '배정_합']].reset_index(drop=True))
    with st.expander('대피소 239곳 스탯카드 전체 보기'):
        cols = ['현장확인점수', '구', '시설명', '유형', '수용인원', '실효_새벽', '실효비율', '배정_합', '혼잡단계', '약자조건', '개방책임', '위험등급', '핵', '화학']
        st.dataframe(card.sort_values(['현장확인점수', '수용인원'], ascending=False)[cols].reset_index(drop=True))

# ------------------------------------------------------------------ 탭 3
with tab3:
    st.header('같은 데이터로 비교: 기존 방식 vs 김백정')
    comp = data['compare']
    old, new = comp.loc['못 들어가는 사람(명)'], comp.loc['정원 넘친 대피소(곳)']
    ev_old = comp.loc['승강기 없는 곳에 간 약자(명)', '기존 방식'] + comp.loc['승강기 여부 모르는 곳에 간 약자(명)', '기존 방식']
    ev_new = comp.loc['승강기 없는 곳에 간 약자(명)', '김백정'] + comp.loc['승강기 여부 모르는 곳에 간 약자(명)', '김백정']
    show(pair_cards([
        ('못 들어가는 사람', '명', comp.loc['못 들어가는 사람(명)', '기존 방식'], comp.loc['못 들어가는 사람(명)', '김백정'], '가까운 곳으로만 보내면 생기는 정원 초과 인원'),
        ('정원 넘친 대피소', '곳', comp.loc['정원 넘친 대피소(곳)', '기존 방식'], comp.loc['정원 넘친 대피소(곳)', '김백정'], '사람이 가는 대피소 중 정원을 넘긴 곳'),
        ('승강기 없거나 모르는 곳에 간 약자', '명', ev_old, ev_new, '지하에 승강기가 없거나 확인 안 된 곳에 배정된 이동약자'),
        ('평균 이동거리', 'm', comp.loc['평균 이동거리(m)', '기존 방식'], comp.loc['평균 이동거리(m)', '김백정'], '김백정이 더 깁니다. 가까운 곳이 차서 다른 곳으로 퍼지기 때문'),
    ]), 190)

    st.subheader('대피소마다 몇 명이 몰리나')
    st.caption('두 지도의 점 크기는 같은 기준(가는 사람 수)입니다. 같은 239곳, 같은 사람들.')
    ca, cb = st.columns(2)
    with ca:
        st.markdown('기존 방식: 가까운 곳으로만')
        legend([(RED, '정원 초과'), (ORANGE, '정원의 70~100%'), (GRAY, '70% 미만'), ('#e3e6ea', '아무도 안 감')])
        ocol = lambda r: '#e3e6ea' if r['기존_몰림'] == 0 else RED if r['몰림배율'] > 1 else ORANGE if r['몰림배율'] >= 0.7 else GRAY
        dots_map(card.sort_values('기존_몰림'), '위도', '경도', ocol, lambda r: 2.5 + min(13, r['기존_몰림'] ** 0.5 / 17),
                 lambda r: '<b>%s</b><br>기존 방식 %s명 → 실효 정원 %s명 (%.1f배)' % (r['시설명'], num(r['기존_몰림']), num(r['실효_새벽']), r['몰림배율']), zoom=10)
    with cb:
        st.markdown('김백정: 들어갈 수 있는 곳으로')
        legend([('#1f4e8c', '80% (상한)'), ('#4a8fd1', '40~80%'), ('#9cc3e6', '40% 미만'), ('#e3e6ea', '아무도 안 감')])
        ncol = lambda r: '#e3e6ea' if r['배정_합'] == 0 else '#1f4e8c' if r['혼잡률'] >= 0.8 else '#4a8fd1' if r['혼잡률'] >= 0.4 else '#9cc3e6'
        dots_map(card.sort_values('배정_합'), '위도', '경도', ncol, lambda r: 2.5 + min(13, r['배정_합'] ** 0.5 / 17),
                 lambda r: '<b>%s</b><br>김백정 %s명 · 혼잡률 %.0f%% (%s)' % (r['시설명'], num(r['배정_합']), r['혼잡률'] * 100, r['혼잡단계']), zoom=10)

    st.subheader('현실 조건을 하나씩 더하면 결과가 어떻게 달라지나')
    st.caption('같은 계산을 6번 돌립니다. 0단계는 서류에 적힌 정원 그대로이고, 1단계부터 5단계까지는 앞 단계 위에 현실 조건을 하나씩 더 얹습니다. '
               '어느 조건이 결과를 얼마나 바꾸는지 따로 떼어 보려는 비교입니다. 아래 그래프의 가로축의 0, 1, 2, 3, 4, 5가 이 단계 번호입니다.')
    stage = data['stage']
    st6 = stage.iloc[:6]
    desc = ['대피소 정원을 서류에 적힌 그대로 씁니다. 11/23에 제출한 최종본과 같은 숫자입니다.',
            '지하주차장에 차가 서 있어 못 쓰는 면적을 뺍니다.',
            '대피소 안의 집기·시설이 차지하는 면적을 뺍니다.',
            '아파트 단지 주민은 동 중심이 아니라 자기 단지 지하주차장에서 출발한다고 계산합니다. 기존 방식에도 똑같이 적용합니다.',
            '배정 규칙을 고칩니다(김백정 쪽만 바뀜). 약자부터 배정, 승강기 없는 곳은 멀리 느끼도록 벌점, 모든 대피소를 먼저 80%까지 채우고 모자랄 때만 그 위로 채워 분산.',
            '약자 1명이 차지하는 자리를 1.43명분으로 계산하고, 승강기 유무를 모르는 곳도 벌점을 줍니다(김백정 쪽만 바뀜).']
    rows = ['<table style="width:100%%;border-collapse:collapse;font-size:13px"><tr style="color:#888;text-align:left">'
            '<th style="padding:4px 6px">단계</th><th style="padding:4px 6px">추가한 현실 조건</th><th style="padding:4px 6px;text-align:right">쓸 수 있는 정원</th>'
            '<th style="padding:4px 6px;text-align:right;color:%s">기존 방식 못 들어감</th><th style="padding:4px 6px;text-align:right;color:%s">김백정 못 들어감</th>'
            '<th style="padding:4px 6px;text-align:right;color:%s">김백정 평균 이동</th></tr>' % (GRAY, BLUE, BLUE)]
    for i, (name, r) in enumerate(st6.iterrows()):
        short = name.split(' ', 1)[1].lstrip('+ ').split(' (')[0] if i else '서류 정원 그대로'
        rows.append('<tr style="border-top:1px solid #eceff2"><td style="padding:6px;white-space:nowrap;font-weight:700">%d. %s</td><td style="padding:6px;color:#555">%s</td>'
                    '<td style="padding:6px;text-align:right;white-space:nowrap">%s명</td><td style="padding:6px;text-align:right;color:%s;white-space:nowrap">%s명</td>'
                    '<td style="padding:6px;text-align:right;color:%s;font-weight:600;white-space:nowrap">%s명</td><td style="padding:6px;text-align:right;color:%s;white-space:nowrap">%s m</td></tr>'
                    % (i, short, desc[i], num(r['정원 합']), GRAY, num(r['기존_못 들어감']), BLUE, num(r['김백정_못 들어감']), BLUE, num(r['김백정_평균거리(m)'])))
    rows.append('</table>')
    show('<div class="card">' + ''.join(rows) + '</div>', 410)
    st.caption('읽는 법: 4·5단계는 김백정의 배정 규칙만 바꾸므로 기존 방식 값은 그대로입니다. 3단계에서 평균 이동이 줄어드는 건 단지 주민이 실제 위치인 자기 단지에서 출발하는 것으로 계산되기 때문입니다. 2단계(집기)는 정원을 0.3%만 줄여 영향이 작습니다. 김백정 못 들어감이 모든 단계에서 0명인 것은 정원이 인구의 2.3배로 충분할 때의 결과이고, 정원이 지금의 절반 아래로 줄면 달라집니다(한계점·개선점 탭의 한계 시험).')
    sl = ['0', '1', '2', '3', '4', '5']
    sv = lambda col: [float(v) for v in stage[col].iloc[:6]]
    ev = lambda who: [a + b for a, b in zip(sv('승강기없는곳 약자_' + who), sv('승강기모름 약자_' + who))]
    show('<div class="grid">' + line_svg('자리가 없어 못 들어가는 사람 (적을수록 좋음)', sl, [('기존 방식', GRAY, sv('기존_못 들어감')), ('김백정', BLUE, sv('김백정_못 들어감'))], unit='명')
         + line_svg('김백정 방식의 평균 이동거리 (짧을수록 좋음)', sl, [('김백정', BLUE, sv('김백정_평균거리(m)'))], unit='m')
         + line_svg('승강기가 없거나 모르는 대피소에 배정된 이동약자: 75세 이상·장애인만 셈 (적을수록 좋음)', sl, [('기존 방식', GRAY, ev('기존')), ('김백정', BLUE, ev('김백정'))], unit='명') + '</div>', 290)
    s0, s5 = st6.iloc[0], st6.iloc[5]
    st.caption('읽는 법: 김백정 방식은 어느 단계에서도 못 들어가는 사람이 0명입니다. 기존 방식은 단계에 따라 %s명에서 %s명이 남습니다. '
               '대신 최종 단계에서 김백정의 평균 이동거리는 %s m로, 기존 방식(%s m)보다 %s m 더 걷습니다. 자리를 고르게 나누는 대가입니다. '
               '약자가 승강기 없거나 모르는 대피소에 배정되는 수는 기존 방식 %s명인 반면 김백정은 %s명(0단계 %s명)입니다.'
               % (num(st6['기존_못 들어감'].min()), num(st6['기존_못 들어감'].max()), num(s5['김백정_평균거리(m)']), num(s5['기존_평균거리(m)']),
                  num(s5['김백정_평균거리(m)'] - s5['기존_평균거리(m)']), num(ev('기존')[5]), num(ev('김백정')[5]), num(ev('김백정')[0])))
    with st.expander('단계별 표 보기'):
        st.dataframe(stage[['정원 합', '기존_못 들어감', '기존_넘친 대피소', '김백정_못 들어감', '김백정_평균거리(m)',
                            '이송지원_인원', '이송지원_동수', '승강기없는곳 약자_김백정', '승강기모름 약자_김백정']])

    st.subheader('가정값을 바꿔도 결론이 같은가 (민감도)')
    st.caption('차량 점유·집기 가정을 낙관/비관으로, 약자 보행속도를 0.7 m/s로 바꿔 다시 계산. 막대 = 기존 방식에서 못 들어가는 사람. 이 범위에서는 정원 합이 2%만 움직여서 결과가 거의 같습니다. 청주 정원이 인구의 2.3배라 여유가 크기 때문이고, 김백정이 특별히 강하다는 뜻이 아닙니다. "한계점·개선점" 탭의 한계 시험에서 훨씬 세게 흔듭니다.')
    sens = data['sens']
    smax = max(sens['기존_못 들어감'].max(), 1)
    body = ['<div class="card">']
    for case, r in sens.iterrows():
        body.append('<div class="row"><div class="lab" style="width:130px">%s</div><div style="flex:1"><div class="bar" style="width:%.1f%%;background:%s"></div></div>'
                    '<div class="val" style="width:78px">%s명</div><div style="width:200px;color:%s;font-weight:600">김백정 %s명 · 평균 %sm</div></div>'
                    % (case, 100 * r['기존_못 들어감'] / smax, GRAY, num(r['기존_못 들어감']), BLUE, num(r['김백정_못 들어감']), num(r['김백정_평균거리(m)'])))
        body.append('<div class="note" style="margin:-2px 0 4px 138px">정원 합 %s명</div>' % num(r['정원 합']))
    body.append('</div>')
    show(''.join(body), 70 + 58 * len(sens))
    with st.expander('민감도 표 보기'):
        st.dataframe(sens[['정원 합', '기존_못 들어감', '기존_넘친 대피소', '김백정_못 들어감', '김백정_평균거리(m)', '이송지원_인원']])


    st.caption('정원을 크게 줄이거나 대피소를 닫았을 때 김백정이 버티는지는 "한계점·개선점" 탭의 한계 시험에서 봅니다.')

# ------------------------------------------------------------------ 탭 4
with tab4:
    st.header('한계점과 개선점')
    st.caption('이 결과를 그대로 믿지 말고 어디까지 믿을 수 있는지 먼저 보세요. 아래 숫자는 이 앱의 결과에서 가져온 값입니다.')
    comp4 = data['compare']
    d_old, d_new = comp4.loc['평균 이동거리(m)', '기존 방식'], comp4.loc['평균 이동거리(m)', '김백정']
    miss_lo, miss_hi = stage['기존_못 들어감'].min(), stage['기존_못 들어감'].max()
    bs_ = dict(zip(data['st_break']['항목'], data['st_break']['값']))['무너지는 정원 비율(%)']
    st.subheader('한계점: 이 결과의 약한 부분')
    lim = [
        ('기록 없음', '과거 대피 기록이 없어 결과는 검증값이 아닌 추정입니다.'),
        ('100% 가정', '전 주민이 배정표를 따른다고 가정했습니다. 비율을 낮추면 안내가 닿는 정도가 관건입니다.'),
        ('%s~%s명' % (num(miss_lo), num(miss_hi)), '단계마다 기존 방식의 못 들어가는 사람이 달라집니다. 김백정은 모든 단계에서 0명입니다.'),
        ('+%sm' % num(d_new - d_old), '모두를 넣는 대신 더 멀리 걷습니다. 평균 이동 %s → %sm (직선거리, 낮 인구는 주민등록 기준).' % (num(d_old), num(d_new))),
        ('정원 합 < 인구', '정원 합이 인구보다 적어지는 지점(지금의 약 %.0f%%)부터는 어떤 방식으로도 전원 수용이 불가능합니다. 정원 큰 대피소 30곳이 파괴되면 김백정도 %s명이 못 들어갑니다(기존 방식 %s명). 그 위에서는 0명이지만 걷는 거리가 2~3km로 멀어집니다.' % (bs_, num(data['st_local'].loc['정원 큰 대피소부터 30곳 파괴', '김백정_못 들어감(평균)']), num(data['st_local'].loc['정원 큰 대피소부터 30곳 파괴', '기존_못 들어감(평균)']))),
        ('자료 없음', '경사로·화장실·비상용품 자료가 없고, 현장 확인 가점의 크기는 팀이 정한 값입니다.'),
    ]
    body = ['<div class="grid">']
    for t, d in lim:
        body.append('<div class="card" style="border-left:6px solid %s"><div style="font-size:24px;font-weight:800;color:%s;line-height:1.15">%s</div>'
                    '<div style="color:#444;line-height:1.5;margin-top:6px">%s</div></div>' % (ORANGE, ORANGE, t, d))
    body.append('</div>')
    show(''.join(body), 340)

    st.subheader('한계 시험: 대피소가 파괴되거나 사라지면 김백정은 어디까지 버티나')
    stb = dict(zip(data['st_break']['항목'], data['st_break']['값']))
    bs, bcap, bpop = stb['무너지는 정원 비율(%)'], stb['무너지는 정원 합'], stb['인구']
    st.caption('전시에는 대피소가 폭격으로 사라지거나 파손되고, 문을 열 사람이 없어 쓸 수 있는 자리가 크게 줄 수 있습니다. 대피소를 무작위로, 한 구 단위로, 한 지점 주변으로, 정원이 큰 곳부터 없애 보았습니다. 없어진 곳은 기존 방식도 가장 가까운 열린 곳을 씁니다. 낮에는 차 점유가 달라져 정원이 달라집니다(주민은 거주지 그대로, 낮 인구 이동 자료는 없습니다). 마지막에는 정원을 일괄로 줄여 한계 지점을 찾았습니다.')
    slx = data['st_local']
    st.markdown('결과: 대피소가 무작위로 40%%까지 사라지거나, 한 구가 통째로 사라지거나, 정원 큰 대피소 20곳이 파괴돼도 못 들어가는 사람은 0명입니다. 대신 걷는 거리가 2~3km로 늘어납니다. 한계는 정원 합이 인구보다 적어지는 지점(지금의 %.0f%%, %s명)입니다. 정원 큰 대피소 30곳이 파괴되면 정원 합이 %s명으로 인구보다 적어져 김백정도 %s명이 못 들어가지만, 기존 방식은 %s명입니다.' % (bs, num(bcap), num(slx.loc['정원 큰 대피소부터 30곳 파괴', '정원 합']), num(slx.loc['정원 큰 대피소부터 30곳 파괴', '김백정_못 들어감(평균)']), num(slx.loc['정원 큰 대피소부터 30곳 파괴', '기존_못 들어감(평균)'])))
    sc2 = data['st_close']
    cmx = max(sc2['기존_못 들어감(평균)'].max(), 1)
    body = ['<div class="card"><div class="t">대피소를 무작위로 없앴을 때 (20번 평균, 회색 막대 = 기존 방식에서 못 들어가는 사람, 오른쪽 파란·빨간 글씨 = 김백정)</div>']
    for fr, r in sc2.iterrows():
        body.append('<div class="row"><div class="lab" style="width:100px">%d%% 닫음</div><div style="flex:1"><div class="bar" style="width:%.1f%%;background:%s"></div></div>'
                    '<div class="val" style="width:80px">%s명</div><div style="width:290px;color:%s;font-weight:600">김백정 평균 %s명 · 최악 %s명 · 평균 %sm</div></div>'
                    % (int(fr), 100 * r['기존_못 들어감(평균)'] / cmx, GRAY, num(r['기존_못 들어감(평균)']), BLUE if r['김백정_못 들어감(평균)'] < 1 else RED,
                       num(r['김백정_못 들어감(평균)']), num(r['김백정_못 들어감(최악)']), num(r['김백정_평균거리(m)'])))
    body.append('</div>')
    show(''.join(body), 60 + 44 * len(sc2))
    sl_ = data['st_local']
    lmx = max(sl_['기존_못 들어감(평균)'].max(), 1)
    body = ['<div class="card"><div class="t">한 구 전체·한 지점 주변·정원 큰 곳부터 대피소가 사라졌을 때, 그리고 낮 정원 (폭격처럼 가까운 곳이 같이 당하는 경우)</div>']
    for nm, r in sl_.iterrows():
        body.append('<div class="row"><div class="lab" style="width:190px">%s</div><div style="flex:1"><div class="bar" style="width:%.1f%%;background:%s"></div></div>'
                    '<div class="val" style="width:80px">%s명</div><div style="width:290px;color:%s;font-weight:600">김백정 평균 %s명 · 최악 %s명 · 평균 %sm</div></div>'
                    % (nm, 100 * r['기존_못 들어감(평균)'] / lmx, GRAY, num(r['기존_못 들어감(평균)']), BLUE if r['김백정_못 들어감(평균)'] < 1 else RED,
                       num(r['김백정_못 들어감(평균)']), num(r['김백정_못 들어감(최악)']), num(r['김백정_평균거리(m)'])))
    body.append('</div>')
    show(''.join(body), 60 + 44 * len(sl_))
    ss = data['st_scale']
    smx = max(ss['기존_못 들어감'].max(), 1)
    body = ['<div class="card"><div class="t">(보조) 정원을 같은 비율로 줄였을 때 = 인구가 같은 비율로 늘어난 것과 같은 계산 (회색 막대 = 기존 방식에서 못 들어가는 사람, 오른쪽 파란·빨간 글씨 = 김백정)</div>']
    for sc, r in ss.iterrows():
        body.append('<div class="row"><div class="lab" style="width:100px">정원 %d%%</div><div style="flex:1"><div class="bar" style="width:%.1f%%;background:%s"></div></div>'
                    '<div class="val" style="width:80px">%s명</div><div style="width:230px;color:%s;font-weight:600">김백정 %s명 · 평균 %sm</div></div>'
                    % (int(sc), 100 * r['기존_못 들어감'] / smx, GRAY, num(r['기존_못 들어감']), BLUE if r['김백정_못 들어감'] < 1 else RED, num(r['김백정_못 들어감']), num(r['김백정_평균거리(m)'])))
    body.append('</div>')
    show(''.join(body), 60 + 44 * len(ss))
    st.caption('읽는 법: 대피소가 사라질수록 두 방식 모두 못 들어가는 사람이 늘지만 김백정은 정원 합이 인구보다 적어지기 전까지 0명으로 버팁니다. 대신 평균 이동거리가 크게 늘어납니다(정원 50%%에서 %sm). 정원이 인구보다 적어진 뒤에도 못 들어가는 사람은 기존 방식보다 적습니다. 진짜 대가는 걷는 거리입니다. 한 구가 통째로 닫히면 사람들은 평균 2~3km를 걸어야 하고(걸어서 30분 안팎 이상), 이 계산은 그 길이 실제로 안전하다는 것까지는 보지 않습니다.' % num(ss.loc[50, '김백정_평균거리(m)']))


    st.subheader('직접 바꿔 보기: 코드 값 하나를 바꾸면 결과가 어떻게 되나')
    st.caption('노트북 상단의 값 한 줄만 바꿔 다시 돌린 결과입니다. 기준은 최종본(약자 먼저 80%까지, 승강기 없음 벌점 300m, 정원 100%)입니다.')
    st.table(pd.DataFrame([
        ['기준 (최종본)', '못 들어감 0명 · 평균 1,213m · 승강기 없는 곳 약자 236명 · 모르는 곳 5,122명', '비교 기준'],
        ['FILL_FIRST 0.80 → 0.95', '평균 1,120m · 승강기 없는 곳 약자 260명 · 모르는 곳 5,069명', '약자를 먼저 채우는 한도'],
        ['NO_EV_PENALTY 300 → 0m', '승강기 없는 곳 약자 236명 → 3,424명 · 평균 1,213m 그대로', '승강기 없는 곳에 붙는 벌점. 빼면 약자가 몰립니다'],
        ['정원 100% → 70%', '김백정 못 들어감 0명 그대로 · 평균 1,213 → 1,721m', '모든 대피소 정원을 같은 비율로 줄임'],
        ['MIN_LIMIT 15 → 10분', '노트북 0단계 검증(11/23 결과)이 일부러 멈춥니다', '약자 이동 한도. 기존 결과와 안 맞으면 알려 주는 안전장치'],
    ], columns=['바꾸는 값', '결과', '이 값의 역할']).set_index('바꾸는 값'))

    st.subheader('개선점: 상태 점수를 배정 계산 안에 넣기')
    st.markdown('처음 구상(B)은 동마다 대피소에 점수를 매겨 각자 가장 높은 곳으로 가는 방식이었습니다. 설명은 쉽지만 두 동이 서로 모르고 같은 곳을 고르면 정원이 넘칩니다. 지금 방식(A)은 한꺼번에 나눠서 못 들어가는 사람을 0명으로 만들었지만 대피소 상태는 승강기 정도만 봅니다. 둘을 합친 방식(C)은 상태 점수를 배정 계산 안에 넣어, 못 들어가는 사람은 0명으로 두면서 상태가 나쁜 대피소로 가는 사람을 줄이려는 것입니다.')
    ABC = '''<svg viewBox="0 0 1664 560" width="100%%" role="img" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans KR,Malgun Gothic,Arial,sans-serif"><g transform="translate(0,0)"><text x="0" y="30" font-size="34" font-weight="700" fill="#14213D">A. 지금 방식</text><text x="0" y="62" font-size="24" fill="#646B78">거리 + 정원 + 한꺼번에 배정</text><circle cx="120" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="120" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">a</text><text x="160" y="133" font-size="24" fill="#3D4555">100명</text><circle cx="330" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="330" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">b</text><text x="370" y="133" font-size="24" fill="#3D4555">100명</text><line x1="120" y1="155" x2="70" y2="262" stroke="#9AA3AD" stroke-width="7.6" stroke-linecap="round"/><text x="71" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">68</text><line x1="120" y1="155" x2="240" y2="262" stroke="#9AA3AD" stroke-width="3.6" stroke-linecap="round"/><text x="204" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">32</text><line x1="330" y1="155" x2="280" y2="262" stroke="#9AA3AD" stroke-width="3.6" stroke-linecap="round"/><text x="281" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">32</text><line x1="330" y1="155" x2="440" y2="262" stroke="#9AA3AD" stroke-width="7.6" stroke-linecap="round"/><text x="409" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">68</text><rect x="26" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="70" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S2 정원 100</text><rect x="216" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="260" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S1 정원 80</text><rect x="406" y="262" width="88" height="52" rx="8" fill="#F8E3D2" stroke="#A84D12" stroke-width="2"/><text x="450" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S3 정원 100</text><text x="0" y="391" font-size="24" fill="#3D4555">S1</text><rect x="44" y="372" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="372" width="176.0" height="22" rx="5" fill="#646B78"/><line x1="220" y1="368" x2="220" y2="398" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="392" font-size="26" font-weight="700" fill="#14213D">80%</text><text x="0" y="427" font-size="24" fill="#3D4555">S2</text><rect x="44" y="408" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="408" width="149.6" height="22" rx="5" fill="#646B78"/><line x1="220" y1="404" x2="220" y2="434" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="428" font-size="26" font-weight="700" fill="#14213D">68%</text><text x="0" y="463" font-size="24" fill="#3D4555">S3</text><rect x="44" y="444" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="444" width="149.6" height="22" rx="5" fill="#646B78"/><line x1="220" y1="440" x2="220" y2="470" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="464" font-size="26" font-weight="700" fill="#14213D">68%</text><text x="0" y="512" font-size="30" font-weight="700" fill="#14213D">못 들어감 0명</text><text x="0" y="548" font-size="28" fill="#3D4555">나쁜 S3에도 68명</text></g><g transform="translate(572,0)"><text x="0" y="30" font-size="34" font-weight="700" fill="#14213D">B. 원래 구상</text><text x="0" y="62" font-size="24" fill="#646B78">동마다 점수 → 각자 최고점으로</text><circle cx="120" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="120" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">a</text><text x="160" y="133" font-size="24" fill="#3D4555">100명</text><circle cx="330" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="330" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">b</text><text x="370" y="133" font-size="24" fill="#3D4555">100명</text><line x1="120" y1="155" x2="70" y2="262" stroke="#9AA3AD" stroke-width="11.1" stroke-linecap="round"/><text x="71" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">100</text><line x1="330" y1="155" x2="280" y2="262" stroke="#9AA3AD" stroke-width="11.1" stroke-linecap="round"/><text x="281" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">100</text><rect x="26" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="70" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S2 정원 100</text><rect x="216" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="260" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S1 정원 80</text><rect x="406" y="262" width="88" height="52" rx="8" fill="#F8E3D2" stroke="#A84D12" stroke-width="2"/><text x="450" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S3 정원 100</text><text x="0" y="391" font-size="24" fill="#3D4555">S1</text><rect x="44" y="372" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="372" width="220.0" height="22" rx="5" fill="#646B78"/><rect x="264" y="372" width="55.0" height="22" rx="5" fill="#C0392B"/><line x1="220" y1="368" x2="220" y2="398" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="392" font-size="26" font-weight="700" fill="#C0392B">125%</text><text x="0" y="427" font-size="24" fill="#3D4555">S2</text><rect x="44" y="408" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="408" width="220.0" height="22" rx="5" fill="#646B78"/><line x1="220" y1="404" x2="220" y2="434" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="428" font-size="26" font-weight="700" fill="#14213D">100%</text><text x="0" y="463" font-size="24" fill="#3D4555">S3</text><rect x="44" y="444" width="220" height="22" rx="5" fill="#E4E1D6"/><line x1="220" y1="440" x2="220" y2="470" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="464" font-size="26" font-weight="700" fill="#14213D">0%</text><text x="0" y="512" font-size="30" font-weight="700" fill="#C0392B">못 들어감 20명</text><text x="0" y="548" font-size="28" fill="#3D4555">S1 넘침 · S3 텅 빔</text></g><g transform="translate(1144,0)"><text x="0" y="30" font-size="34" font-weight="700" fill="#14213D">C. 합친 방식</text><text x="0" y="62" font-size="24" fill="#646B78">상태 점수 + 정원 + 한꺼번에 배정</text><circle cx="120" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="120" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">a</text><text x="160" y="133" font-size="24" fill="#3D4555">100명</text><circle cx="330" cy="125" r="30" fill="#EFEDE6" stroke="#646B78" stroke-width="2"/><text x="330" y="135" font-size="30" font-weight="700" text-anchor="middle" fill="#14213D">b</text><text x="370" y="133" font-size="24" fill="#3D4555">100명</text><line x1="120" y1="155" x2="70" y2="262" stroke="#9AA3AD" stroke-width="8.9" stroke-linecap="round"/><text x="71" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">80</text><line x1="120" y1="155" x2="240" y2="262" stroke="#9AA3AD" stroke-width="2.5" stroke-linecap="round"/><text x="204" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">20</text><line x1="330" y1="155" x2="280" y2="262" stroke="#9AA3AD" stroke-width="4.9" stroke-linecap="round"/><text x="281" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">44</text><line x1="330" y1="155" x2="440" y2="262" stroke="#9AA3AD" stroke-width="6.2" stroke-linecap="round"/><text x="409" y="205" font-size="26" font-weight="700" text-anchor="middle" fill="#3D4555">56</text><rect x="26" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="70" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S2 정원 100</text><rect x="216" y="262" width="88" height="52" rx="8" fill="#DCE8F5" stroke="#2F5D8C" stroke-width="2"/><text x="260" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S1 정원 80</text><rect x="406" y="262" width="88" height="52" rx="8" fill="#F8E3D2" stroke="#A84D12" stroke-width="2"/><text x="450" y="347" font-size="24" text-anchor="middle" fill="#3D4555">S3 정원 100</text><text x="0" y="391" font-size="24" fill="#3D4555">S1</text><rect x="44" y="372" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="372" width="176.0" height="22" rx="5" fill="#646B78"/><line x1="220" y1="368" x2="220" y2="398" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="392" font-size="26" font-weight="700" fill="#14213D">80%</text><text x="0" y="427" font-size="24" fill="#3D4555">S2</text><rect x="44" y="408" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="408" width="176.0" height="22" rx="5" fill="#646B78"/><line x1="220" y1="404" x2="220" y2="434" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="428" font-size="26" font-weight="700" fill="#14213D">80%</text><text x="0" y="463" font-size="24" fill="#3D4555">S3</text><rect x="44" y="444" width="220" height="22" rx="5" fill="#E4E1D6"/><rect x="44" y="444" width="123.2" height="22" rx="5" fill="#646B78"/><line x1="220" y1="440" x2="220" y2="470" stroke="#14213D" stroke-width="2" stroke-dasharray="4 4"/><text x="330" y="464" font-size="26" font-weight="700" fill="#14213D">56%</text><text x="0" y="512" font-size="30" font-weight="700" fill="#14213D">못 들어감 0명</text><text x="0" y="548" font-size="28" fill="#3D4555">나쁜 S3는 56명으로 감소</text></g></svg>'''
    show('<div class="card">' + ABC + '<div class="note">가상 예시(두 동·세 대피소)이고 숫자는 설명용입니다. 청주 자료로는 아직 검증하지 않았습니다. 막대의 점선은 80% 선입니다.</div></div>', 430)
    st.markdown('- 쓸 수 있는 상태 항목: 승강기, 개방 책임, 노후, 주변 위험 (모두 이 앱의 현장 확인 목록에 쓴 자료)\n'
                '- 쓸 수 없는 항목: 급수시설·내부 시설은 청주 공개 자료가 없습니다\n'
                '- 현장 확인으로 가정(재차율, 새벽 개방, 승강기 유무)을 실측값으로 바꾸기\n'
                '- 담당자가 입력하는 실시간 혼잡도, 생활인구로 낮 시나리오, 도로망으로 실제 거리\n'
                '- 재난문자에 동별 1순위 대피소 링크, 통신이 끊겨도 쓰도록 동별 배정표를 미리 인쇄·게시')
