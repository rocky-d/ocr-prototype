import difflib
import requests
import streamlit as st

BASE_URL = "http://localhost:8000"

ocr_ids = st.session_state.setdefault("ocr_ids", {})


def home_page() -> None:
    st.title("OCR PROTOTYPE")


def ocr_page() -> None:
    st.title("OCR")
    with st.form("__ocr_submit_form__", border=False):
        uploaded_file = st.file_uploader(
            "File",
            type=["png", "jpg", "jpeg", "pdf"],
            label_visibility="collapsed",
        )
        ocr_engine = st.selectbox(
            "OCR Engine",
            ["PaddleocrEngine", "EasyocrEngine"],
            index=None,
        )
        pressed = st.form_submit_button("Confirm")
        if pressed:
            if uploaded_file is None:
                st.error("File")
            elif ocr_engine is None:
                st.error("OCR Engine")
            else:
                file = uploaded_file.read()
                file_name = uploaded_file.name
                file_type = uploaded_file.name.rsplit(sep=".", maxsplit=1)[-1]
                files = {"file": (file_name, file, "pdf")}
                data = {
                    "ocr_engine": ocr_engine,
                    "file_name": file_name,
                    "file_type": file_type,
                }
                resp = requests.post(f"{BASE_URL}/ocr", data=data, files=files)
                if resp.ok:
                    st.success("OK")
                    body = resp.json()
                    ocr_ids[body["ocr_id"]] = None
                else:
                    st.error(resp.json())


def check_page() -> None:
    st.title("Chcek")

    texts = {}

    def tab(
        key: str,
    ) -> None:
        ocr_id = st.selectbox(
            "OCR ID",
            ocr_ids.keys(),
            index=None,
            key=key + "selectbox",
        )
        if ocr_id is None:
            return
        resp = requests.get(f"{BASE_URL}/check/{ocr_id}")
        if resp.ok:
            st.success("OK")
            body = resp.json()
            body["elapsed"] = None
            if body["t0"] is not None and body["t1"] is not None:
                body["elapsed"] = body["t1"] - body["t0"]
            if body["texts"] is not None:
                texts[key] = body["texts"]
            st.json(body, expanded=1)
        else:
            st.error(resp.json())

    tab1, tab2 = st.columns(2)
    with tab1:
        tab("tab1")
    with tab2:
        tab("tab2")
    with st.expander("Difference", expanded=True):
        differ = difflib.HtmlDiff()
        html_diff = differ.make_file(texts.get("tab1", ""), texts.get("tab2", ""))
        st.html(html_diff)


def search_page() -> None:
    st.title("Search")

    s = st.text_input("Search")
    url = f"{BASE_URL}/search"
    params = None if 0 == len(s) else {"s": s}
    resp = requests.get(url, params=params)
    if resp.ok:
        st.success("OK")
        body = resp.json()
        for row in resp.json():
            with st.expander(row["ocr_id"], expanded=False):
                st.json(row, expanded=1)
    else:
        st.error(resp.json())


def main() -> None:
    st.set_page_config(
        page_title="OCR PROTOTYPE",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    home_pg = st.Page(
        home_page,
        title="Home",
        default=True,
    )
    ocr_pg = st.Page(
        ocr_page,
        title="OCR",
        url_path="ocr",
    )
    check_pg = st.Page(
        check_page,
        title="Check",
        url_path="check",
    )
    search_pg = st.Page(
        search_page,
        title="Search",
        url_path="search",
    )
    pg = st.navigation(
        {
            "OCR PROTOTYPE": [
                home_pg,
            ],
            "PANEL": [
                ocr_pg,
                check_pg,
                search_pg,
            ],
        },
    )
    pg.run()


if __name__ == "__main__":
    main()
