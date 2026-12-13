
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from analyzer import parse_chat, analyze

st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide"
)

st.title("💬 WhatsApp Chat Analyzer")
st.write("Upload your WhatsApp exported chat and explore your messaging patterns.")

uploaded_file = st.file_uploader(
    "Upload WhatsApp chat (.txt)",
    type=["txt"]
)

if uploaded_file is not None:

    temp_path = Path("data") / "uploaded_chat.txt"
    temp_path.parent.mkdir(exist_ok=True)
    temp_path.write_bytes(uploaded_file.getvalue())

    try:
        messages = parse_chat(temp_path)

        if not messages:
            st.error("No messages found. Please check your chat file.")
            st.stop()

        report = analyze(messages)

        st.success("Chat analysed successfully!")

        st.subheader("📊 Chat Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Messages", report["total"])
        col2.metric("Total Words", report["total_words"])
        col3.metric("Participants", len(report["participants"]))
        col4.metric("Busiest Hour", f'{report["busiest_hour"]:02d}:00')

        st.divider()

        st.subheader("👥 Participant Activity")

        participant_df = pd.DataFrame(
            list(report["participants"].items()),
            columns=["Participant", "Messages"]
        )

        st.bar_chart(
            participant_df.set_index("Participant")
        )

        st.subheader("📅 Monthly Activity")

        monthly_df = pd.DataFrame(
            list(report["monthly"].items()),
            columns=["Month", "Messages"]
        ).sort_values("Month")

        st.line_chart(
            monthly_df.set_index("Month")
        )

        st.subheader("⏰ Hourly Activity")

        hourly_counts = pd.Series(
            report["hours"]
        ).value_counts().reindex(
            range(24), fill_value=0
        )

        st.bar_chart(hourly_counts)

        st.subheader("🔥 Weekday Activity Heatmap")

        fig, ax = plt.subplots(figsize=(12, 5))

        heatmap = ax.imshow(
            report["weekday_hour"],
            aspect="auto",
            cmap="YlOrRd"
        )

        ax.set_xticks(range(24))
        ax.set_yticks(range(7))

        ax.set_yticklabels([
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ])

        ax.set_xlabel("Hour of Day")
        ax.set_ylabel("Day of Week")

        fig.colorbar(
            heatmap,
            ax=ax,
            label="Number of Messages"
        )

        st.pyplot(fig)
        plt.close(fig)

        st.subheader("📝 Most Common Words")

        words_df = pd.DataFrame(
            report["top_words"],
            columns=["Word", "Frequency"]
        )

        st.dataframe(words_df, use_container_width=True)

        st.subheader("😀 Most Used Emojis")

        emojis_df = pd.DataFrame(
            report["top_emojis"],
            columns=["Emoji", "Frequency"]
        )

        st.dataframe(emojis_df, use_container_width=True)

    except Exception as error:
        st.error(f"Could not analyse this chat: {error}")

else:
    st.info("👆 Upload a WhatsApp exported chat file to get started.")
