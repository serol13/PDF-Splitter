import streamlit as st
from pypdf import PdfReader, PdfWriter
import io
import zipfile

st.set_page_config(page_title="PDF Page Splitter", page_icon="📄", layout="centered")

st.title("📄 PDF Page Splitter")
st.write("Upload a PDF and split it into individual pages, or extract a custom page range.")

uploaded_file = st.file_uploader("Upload a PDF file", type=["pdf"])

if uploaded_file is not None:
    reader = PdfReader(uploaded_file)
    num_pages = len(reader.pages)
    st.success(f"Loaded **{uploaded_file.name}** — {num_pages} pages")

    mode = st.radio(
        "How do you want to split it?",
        ["Every page as a separate PDF (ZIP)", "Custom page range"],
        horizontal=False,
    )

    if mode == "Every page as a separate PDF (ZIP)":
        if st.button("Split & Download ZIP", type="primary"):
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)
                    page_buffer = io.BytesIO()
                    writer.write(page_buffer)
                    zf.writestr(f"page_{i+1}.pdf", page_buffer.getvalue())
            zip_buffer.seek(0)

            st.download_button(
                label="⬇️ Download ZIP of all pages",
                data=zip_buffer,
                file_name=f"{uploaded_file.name.rsplit('.', 1)[0]}_pages.zip",
                mime="application/zip",
            )

    else:
        col1, col2 = st.columns(2)
        with col1:
            start_page = st.number_input("Start page", min_value=1, max_value=num_pages, value=1)
        with col2:
            end_page = st.number_input("End page", min_value=1, max_value=num_pages, value=num_pages)

        if start_page > end_page:
            st.error("Start page must be less than or equal to end page.")
        else:
            if st.button("Extract Range & Download PDF", type="primary"):
                writer = PdfWriter()
                for i in range(start_page - 1, end_page):
                    writer.add_page(reader.pages[i])
                out_buffer = io.BytesIO()
                writer.write(out_buffer)
                out_buffer.seek(0)

                st.download_button(
                    label=f"⬇️ Download pages {start_page}-{end_page}",
                    data=out_buffer,
                    file_name=f"{uploaded_file.name.rsplit('.', 1)[0]}_p{start_page}-{end_page}.pdf",
                    mime="application/pdf",
                )

    with st.expander("Preview page count / info"):
        st.write(f"Total pages: {num_pages}")
        meta = reader.metadata
        if meta:
            st.write(f"Title: {meta.title or 'N/A'}")
            st.write(f"Author: {meta.author or 'N/A'}")
else:
    st.info("👆 Upload a PDF to get started.")
