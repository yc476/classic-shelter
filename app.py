# 클래식 — 전시 대피소 사전 배정 (스트림릿 앱)
# 이 앱은 계산하지 않는다. 노트북(클래식_통합본.ipynb)이 만든 '결과' 폴더의 CSV만 읽어서 보여 준다.
# -> 노트북과 앱의 숫자가 항상 같다. 계산을 바꾸면 노트북을 다시 돌리고 '결과' 폴더를 다시 올린다.
import os
import pandas as pd
import streamlit as st
try:
    from streamlit.components.v1 import html
except ImportError:
    html = None

RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '결과')

st.set_page_config(page_title='클래식 — 전시 대피소 사전 배정', layout='wide')
if html is not None:
    # 크롬이 이 페이지를 영어로 보고 자동 번역하면 한국어가 이상하게 바뀜 -> 번역하지 말라고 표시
    html("<script>const d = window.parent.document; d.documentElement.lang = 'ko';"
         " d.documentElement.setAttribute('translate', 'no'); d.body.classList.add('notranslate');</script>", height=0)


@st.cache_data
def load():
    def read(name, **kw):
        return pd.read_csv(os.path.join(RESULT, name), encoding='utf-8-sig', **kw)
    return {
        'card': read('결과_대피소_스탯카드.csv'),
        'plan': read('결과_배정표.csv'),
        'guide': read('결과_동별_안내와_취약도.csv'),
        'stage': read('결과_단계별.csv', index_col=0),
        'compare': read('결과_기존vs클래식.csv', index_col=0),
        'sens': read('결과_민감도.csv', index_col=0),
        'region': read('결과_구별요약.csv', index_col=0),
        'info': read('결과_정보.csv'),
    }


data = load()
card, plan, guide = data['card'], data['plan'], data['guide']
info = dict(zip(data['info']['항목'], data['info']['값']))

STAGE_COLOR = {'여유': '#2563a6', '보통': '#2563a6', '혼잡': '#e08a00', '만석': '#c0392b'}


def rate_color(rate):
    if rate < 0.5:
        return '#c0392b'
    if rate < 0.7:
        return '#e08a00'
    return '#2563a6'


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
    # 한국은 이 지도가 13단계까지만 있어서 더 확대하면 13단계 그림을 키워서 보여 줌
    esri = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_%s/MapServer/tile/{z}/{y}/{x}'
    m = folium.Map(location=center, zoom_start=zoom, tiles=None)          # CartoDB는 이제 API 키가 필요해서 Esri 회색 지도
    folium.TileLayer(esri % 'Base', attr='Esri', name='바탕', max_native_zoom=13, max_zoom=18).add_to(m)
    folium.TileLayer(esri % 'Reference', attr='Esri', name='지명', overlay=True, max_native_zoom=13, max_zoom=18).add_to(m)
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
st.sidebar.title('클래식')
st.sidebar.caption('가까운 대피소가 아니라, 들어갈 수 있는 대피소로')
st.sidebar.markdown('기준: 대피소 %s · %s · 인구 %s' % (info.get('대피소', ''), info.get('동', ''), info.get('인구', '')))
st.sidebar.markdown('시나리오: %s' % info.get('시나리오', ''))
st.sidebar.markdown('결과 파일 생성일: %s' % info.get('생성일', ''))
st.sidebar.caption('숫자는 노트북(클래식_통합본.ipynb) 결과 그대로. 지도 색: 빨강 실효 50% 미만 · 주황 50~70% · 파랑 70% 이상')

tab1, tab2, tab3 = st.tabs(['대피소 지도·추천', '지역 수요·공급 분석', '기존 방식 vs 클래식'])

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
    st.subheader('구별 수용률: 서류 vs 실효 (새벽)')
    st.bar_chart(region[['서류 수용률(%)', '실효 수용률(%)']])
    st.dataframe(region)

    st.subheader('43개 동 취약도 순위')
    st.caption('수요 압박 30 (기존 방식이면 못 들어가는 비율) · 약자 비중 25 · 도보 한계 25 (이동약자 중 15분 밖) · 대피소 질 20 (배정 대피소 실효 비율). 각 항목은 43개 동 안에서 0~1로 맞춘 뒤 가중합.')
    vul = guide.sort_values('순위')[['순위', '구', '동', '취약도', '수요압박', '약자비중', '도보한계', '대피소질', '이송지원']]
    st.bar_chart(vul.head(10).set_index('동')['취약도'])
    st.dataframe(vul.reset_index(drop=True))

    st.subheader('대피소 스탯카드 (현장 확인 순위)')
    st.caption('현장 확인 가점: 승강기 없는데 약자 배정 +2 · 승강기 모르는데 약자 배정 +1 · 새벽 개방 불확실 +2 · 80% 넘게 참 +2 · 1996년 이전 준공 +1 · 주변 위험 높음 +1')
    cols = ['현장확인점수', '구', '시설명', '유형', '수용인원', '실효_새벽', '실효비율', '배정_합', '혼잡단계', '약자조건', '개방책임',
            '위험등급', '핵', '화학']
    st.dataframe(card.sort_values(['현장확인점수', '수용인원'], ascending=False)[cols].reset_index(drop=True))

# ------------------------------------------------------------------ 탭 3
with tab3:
    st.header('같은 데이터로 비교: 기존 방식 vs 클래식')
    comp = data['compare']
    k1, k2, k3, k4 = st.columns(4)
    k1.metric('못 들어가는 사람', '%s → %s명' % (format(int(comp.loc['못 들어가는 사람(명)', '기존 방식']), ','),
                                          format(int(comp.loc['못 들어가는 사람(명)', '클래식']), ',')))
    k2.metric('정원 넘친 대피소', '%d → %d곳' % (comp.loc['정원 넘친 대피소(곳)', '기존 방식'], comp.loc['정원 넘친 대피소(곳)', '클래식']))
    k3.metric('평균 이동거리', '%d → %dm' % (comp.loc['평균 이동거리(m)', '기존 방식'], comp.loc['평균 이동거리(m)', '클래식']))
    no_ev = comp.loc['승강기 없는 곳에 간 약자(명)'] + comp.loc['승강기 여부 모르는 곳에 간 약자(명)']
    k4.metric('승강기 없거나 모르는 곳에 간 약자', '%s → %s명' % (format(int(no_ev['기존 방식']), ','), format(int(no_ev['클래식']), ',')))
    st.dataframe(comp)

    st.subheader('요소를 한 번에 하나씩 더할 때')
    st.caption('0단계 = 11/23 최종본(서류 정원, 동 중심점 출발). 1~2 실효 정원 감점(차량, 집기), 3 출발점 보정, 4 배정 규칙 개선, 5 대피소 안 약자 조건(약자 1인 1.43㎡, 승강기 모름 벌점).')
    stage = data['stage']
    st.dataframe(stage[['정원 합', '기존_못 들어감', '기존_넘친 대피소', '클래식_못 들어감', '클래식_평균거리(m)',
                        '이송지원_인원', '이송지원_동수', '승강기없는곳 약자_클래식', '승강기모름 약자_클래식']])

    st.subheader('가정값을 바꿔도 결론이 같은가 (민감도)')
    st.dataframe(data['sens'][['정원 합', '기존_못 들어감', '기존_넘친 대피소', '클래식_못 들어감', '클래식_평균거리(m)', '이송지원_인원']])
