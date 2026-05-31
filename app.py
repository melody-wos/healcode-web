import streamlit as st
from supabase import create_client, Client
from datetime import datetime

# 1. Supabase 연결 설정 (본인 키로 변경 필수!)
SUPABASE_URL = "https://pgqfevzxcsrqbrfulkzw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBncWZldnp4Y3NycWJyZnVsa3p3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODAxODQ4ODgsImV4cCI6MjA5NTc2MDg4OH0.-6yo16t7M0DtHfEcM4RLkmCciE_Q1ODMGrK1MBj8EgY"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="HealCode", page_icon="🏥", layout="wide")

# 세션 초기화
if "user" not in st.session_state:
    st.session_state.user = None
if "profile" not in st.session_state:
    st.session_state.profile = None

# ----------------------------------------
# 사이드바: 로그인 / 메뉴 네비게이션
# ----------------------------------------
with st.sidebar:
    st.title("🏥 HealCode")
    st.divider()

    # 로그인 되어있지 않은 경우
    if st.session_state.user is None:
        st.subheader("로그인 / 회원가입")
        tab1, tab2 = st.tabs(["로그인", "가입하기"])
        
        with tab1:
            login_email = st.text_input("이메일", key="login_email")
            login_pw = st.text_input("비밀번호", type="password", key="login_pw")
            if st.button("로그인"):
                try:
                    res = supabase.auth.sign_in_with_password({"email": login_email, "password": login_pw})
                    prof_data = supabase.table("user_profile").select("*").eq("email", login_email).execute()
                    
                    if prof_data.data:
                        profile = prof_data.data[0]
                        if not profile['is_approved'] and profile['role'] != 'manager':
                            st.error("🚨 매니저의 가입 승인을 기다리는 중입니다.")
                            supabase.auth.sign_out()
                        else:
                            st.session_state.user = res.user
                            st.session_state.profile = profile
                            st.success("로그인 성공!")
                            st.rerun()
                except Exception as e:
                    st.error("이메일/비밀번호 오류입니다.")

        with tab2:
            st.write("새로운 HealCoder가 되어주세요!")
            sign_email = st.text_input("이메일", key="sign_email")
            sign_pw = st.text_input("비밀번호 (6자리 이상)", type="password", key="sign_pw")
            sign_role = st.selectbox("당신의 아이덴티티는?", ["healer", "crafter"])
            if st.button("가입 신청"):
                try:
                    res = supabase.auth.sign_up({"email": sign_email, "password": sign_pw})
                    supabase.table("user_profile").insert({
                        "email": sign_email, "role": sign_role, "points": 0, "is_approved": False
                    }).execute()
                    st.success("🎉 가입 신청 완료! 매니저 승인 후 로그인 가능합니다.")
                except Exception as e:
                    st.error(f"가입 실패: {e}")
    
    # 로그인 된 경우
    else:
        st.success(f"🟢 {st.session_state.profile['email']} 님")
        if st.button("로그아웃"):
            supabase.auth.sign_out()
            st.session_state.user = None
            st.session_state.profile = None
            # 로그아웃 시 게시판 화면 상태도 초기화
            if 'board_mode' in st.session_state:
                st.session_state.board_mode = 'list' 
            st.rerun()

    st.divider()
    # 전체 메뉴 네비게이션
    menu = st.radio("📌 메뉴 이동", ["🏠 Home (소개)", "👥 Members (구성원)", "🚀 Projects (게시판)", "📞 Join & Contact", "👤 My Page"])


# ----------------------------------------
# 메인 화면: 선택한 메뉴에 따라 화면 분기
# ----------------------------------------

if menu == "🏠 Home (소개)":
    st.title("We heal patients, with code and 🏥")
    st.write("보건의료인 X 엔지니어 연합 커뮤니티, **HealCode**입니다.")
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        st.info("### 🩺 Healer\n**치유하는 사람**\n\n임상 현장의 니즈를 발굴하고 의학적 통찰을 제공하는 보건의료계열 진입자")
    with col2:
        st.success("### 💻 Crafter\n**기술자, 장인**\n\n도메인 지식을 바탕으로 문제를 해결하고 아이디어를 실제 코드로 구현하는 공학계열 진입자")
        
    st.divider()
    st.subheader("📜 Community Culture")
    st.write("""
    - 이 채널에서는 가급적 상호간에 **존칭을 사용**해주세요.
    - 선배님, 후배님 등의 호칭보다는 **닉네임/or 닉네임+님** 자를 붙여서 호칭해주세요. (ex. 우키, 톰 등)
    - **개발을 잘하면 미성년자여도 형입니다.** 우리 커뮤니티는 나이나 학번으로 우선순위를 정하지 않습니다.
    - HealCode는 **자발적 참여**를 독려합니다. 원할 때는 언제나 들어올 수 있고 언제든 나갈 수 있습니다. (다만 디스코드 QR 코딩테스트는 다시 해야 합니다😉)
    """)

elif menu == "👥 Members (구성원)":
    st.title("HealCoders")
    st.write("HealCode를 함께 만들어가는 열정적인 멤버들입니다.")
    st.divider()
    st.write("💎 **김철수 (대표)** - 매니저")
    st.write("🍃 **이영희** - Healer")
    st.write("🔑 **박지민** - Crafter")
    st.write("🥈 **최현우** - Crafter")

elif menu == "🚀 Projects (게시판)":
    
    # 📌 게시판 안에서의 '화면 이동'을 제어하는 세션 변수 생성
    if 'board_mode' not in st.session_state:
        st.session_state.board_mode = 'list' # 기본값은 목록 보기
    if 'edit_id' not in st.session_state:
        st.session_state.edit_id = None      # 수정할 게시글 ID 저장용

    # [1] 게시글 목록 화면
    if st.session_state.board_mode == 'list':
        col1, col2 = st.columns([8, 2])
        with col1:
            st.title("프로젝트 갤러리")
            st.write("HealCode 멤버들의 실제 성과와 아이디어를 나누는 공간입니다.")
        with col2:
            st.write("") # 상단 여백
            if st.session_state.user:
                # 새글작성 버튼 클릭 시 board_mode를 'write'로 변경하고 새로고침
                if st.button("✏️ 새글작성", use_container_width=True):
                    st.session_state.board_mode = 'write'
                    st.rerun()

        st.divider()

        # DB에서 최신순으로 글 불러오기
        board_data = supabase.table("projects").select("*").order("created_at", desc=True).execute()
        
        if not board_data.data:
            st.info("아직 등록된 프로젝트가 없습니다. 멋진 결과물을 공유해보세요!")
            
        for post in board_data.data:
            with st.container():
                st.subheader(post['title'])
                st.caption(f"작성자: {post['author_email']} | 작성일: {post['created_at'][:10]}")
                st.write(post['content'])
                
                # 📌 글 작성자 본인이거나, 매니저일 때만 수정/삭제 버튼 노출
                if st.session_state.user and (st.session_state.profile['email'] == post['author_email'] or st.session_state.profile['role'] == 'manager'):
                    c1, c2, c3 = st.columns([8, 1, 1])
                    if c2.button("수정", key=f"edit_{post['id']}"):
                        st.session_state.edit_id = post['id']
                        st.session_state.board_mode = 'edit'
                        st.rerun()
                    if c3.button("삭제", key=f"del_{post['id']}"):
                        supabase.table("projects").delete().eq("id", post['id']).execute()
                        st.success("게시글이 삭제되었습니다.")
                        st.rerun()
                st.divider()

    # [2] 새 게시글 작성 화면
    elif st.session_state.board_mode == 'write':
        st.title("✏️ 새 프로젝트 작성")
        st.divider()
        
        new_title = st.text_input("프로젝트 제목", placeholder="ex) NICU 혈동태학 모니터링 데이터 대시보드")
        new_content = st.text_area("결과물 설명 및 링크", height=250)
        
        col1, col2 = st.columns([1, 1])
        if col1.button("게시글 올리기", use_container_width=True):
            if new_title and new_content:
                supabase.table("projects").insert({
                    "author_email": st.session_state.profile['email'],
                    "title": new_title,
                    "content": new_content
                }).execute()
                # 작성 완료 후 목록 화면으로 돌아가기
                st.session_state.board_mode = 'list'
                st.rerun()
            else:
                st.warning("제목과 내용을 모두 입력해주세요.")
        
        if col2.button("취소", use_container_width=True):
            st.session_state.board_mode = 'list'
            st.rerun()

    # [3] 기존 게시글 수정 화면
    elif st.session_state.board_mode == 'edit':
        st.title("📝 게시글 수정")
        st.divider()
        
        # 선택한 게시글의 기존 데이터 불러오기
        post_to_edit = supabase.table("projects").select("*").eq("id", st.session_state.edit_id).single().execute()
        
        if post_to_edit.data:
            edit_title = st.text_input("프로젝트 제목", value=post_to_edit.data['title'])
            edit_content = st.text_area("결과물 설명 및 링크", value=post_to_edit.data['content'], height=250)
            
            col1, col2 = st.columns([1, 1])
            if col1.button("수정 완료", use_container_width=True):
                supabase.table("projects").update({
                    "title": edit_title,
                    "content": edit_content
                }).eq("id", st.session_state.edit_id).execute()
                
                # 수정 완료 후 목록 화면으로 돌아가기
                st.session_state.edit_id = None
                st.session_state.board_mode = 'list'
                st.rerun()
                
            if col2.button("취소", use_container_width=True):
                st.session_state.edit_id = None
                st.session_state.board_mode = 'list'
                st.rerun()

elif menu == "📞 Join & Contact":
    st.title("Join Us & Contact")
    st.divider()
    st.subheader("🚀 지원하기")
    st.write("의료의 미래를 함께 코딩할 멤버를 찾습니다. 아래 폼을 통해 지원해주세요!")
    st.markdown("[👉 **HealCode 지원서 작성하기 (구글폼 링크)**](#)") 
    
    st.divider()
    st.subheader("📬 연락처")
    st.write("- **Email**: contact@healcode.com")
    st.write("- **Instagram**: @healcode_official")

elif menu == "👤 My Page":
    if not st.session_state.user:
        st.warning("로그인 후 이용할 수 있는 페이지입니다.")
    else:
        st.title("My Page")
        st.write("내 활동 정보와 권한을 확인합니다.")
        st.divider()
        
        prof = st.session_state.profile
        col1, col2 = st.columns(2)
        col1.metric("나의 아이덴티티 (Role)", prof['role'].upper())
        col2.metric("나의 누적 포인트", f"{prof['points']} PTS")
        
        if prof['role'] == "manager":
            st.divider()
            st.subheader("👑 매니저 전용: 가입 승인 대기열")
            pending_users = supabase.table("user_profile").select("*").eq("is_approved", False).execute()
            
            if len(pending_users.data) == 0:
                st.write("현재 승인 대기 중인 회원이 없습니다.")
            else:
                for p_user in pending_users.data:
                    c1, c2 = st.columns([3, 1])
                    c1.write(f"📧 {p_user['email']} (지원 파트: **{p_user['role']}**)")
                    if c2.button("가입 승인", key=f"approve_{p_user['id']}"):
                        supabase.table("user_profile").update({"is_approved": True}).eq("id", p_user['id']).execute()
                        st.success(f"{p_user['email']} 님이 승인되었습니다!")
                        st.rerun()