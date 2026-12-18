from datetime import date, timedelta
import streamlit as st
import pandas as pd
import plotly.express as px
from movieintel.db import init_db
from movieintel.service import ingest_csv_bytes, get_history, train, get_counts
from movieintel.model import forecast_curve

st.set_page_config(page_title="Movie Price Intelligence",page_icon="🎬",layout="wide")
init_db()
st.markdown("<style>.block-container{max-width:1250px;padding-top:1.4rem}.hero{padding:1.3rem;border:1px solid #7775;border-radius:18px}</style>",unsafe_allow_html=True)
st.markdown("<div class='hero'><div>INDORE · CINEMA PRICE INTELLIGENCE</div><h1>🎬 Movie Price Intelligence</h1><p>Track historical ticket quotes, evaluate theatre pricing patterns and estimate a lower-cost booking window.</p></div>",unsafe_allow_html=True)
st.warning("Live BookMyShow, PVR INOX and District feeds are not connected. Only imported observations are analysed. Do not interpret this dashboard as a live quote.")
with st.sidebar:
    st.header("Data collection")
    st.caption("Import timestamped observations obtained through authorised sources or your own manual checks.")
    file=st.file_uploader("Upload price history CSV",type=["csv"])
    if st.button("Import observations",disabled=file is None,use_container_width=True):
        try:
            n=ingest_csv_bytes(file.getvalue()); st.success(f"Imported {n} snapshots.")
        except Exception as e: st.error(str(e))
    st.download_button("Download CSV template", "captured_at,show_date,city,theatre,movie,showtime,ticket_price_inr,occupancy_pct,format,seat_class\n2026-11-01,2026-11-08,Indore,Example Theatre,Example Movie,19:00,220,60,2D,Regular\n", "movie_price_snapshots_template.csv", "text/csv",use_container_width=True)

history=get_history("Indore")
a,b,c=st.columns(3); a.metric("Stored snapshots",f"{len(history):,}"); b.metric("Theatres",int(history.theatre.nunique()) if not history.empty else 0); c.metric("Movies",int(history.movie.nunique()) if not history.empty else 0)
if history.empty:
    st.info("Your database is empty. Import a CSV containing real, timestamped observations to begin. The sample synthetic CSV is for interface testing only and must not be used to claim market accuracy.")
    st.stop()

st.subheader("Historical market overview")
history["captured_at"]=pd.to_datetime(history.captured_at)
fig=px.line(history.sort_values("captured_at"),x="captured_at",y="ticket_price_inr",color="theatre",hover_data=["movie","showtime","platform"],labels={"captured_at":"Observation time","ticket_price_inr":"Ticket price (₹)"})
st.plotly_chart(fig,use_container_width=True)
st.dataframe(history.sort_values("captured_at",ascending=False).head(100),use_container_width=True,hide_index=True)

st.subheader("Forecast a future show")
try:
    model,mae,ntr,nte,featured=train("Indore")
    st.caption(f"Chronological validation MAE: ₹{mae:.2f} · Train rows: {ntr:,} · Later test rows: {nte:,}. This is historical validation, not a guarantee.")
    with st.form("forecast"):
        x,y=st.columns(2)
        theatres=sorted(history.theatre.unique()); movies=sorted(history.movie.unique())
        theatre=x.selectbox("Theatre",theatres); movie=y.selectbox("Movie",movies)
        show_day=x.date_input("Show date",date.today()+timedelta(days=7),min_value=date.today())
        showtime=y.text_input("Showtime (HH:MM)","19:00")
        occupancy=st.slider("Expected occupancy (%)",0,100,50)
        fmt=x.selectbox("Format",sorted(history.format.unique())); seat=y.selectbox("Seat class",sorted(history.seat_class.unique()))
        submit=st.form_submit_button("Predict booking window",type="primary",use_container_width=True)
    if submit:
        req={"city":"Indore","theatre":theatre,"movie":movie,"show_date":show_day,"showtime":showtime,"occupancy_pct":occupancy,"format":fmt,"seat_class":seat}
        try:
            curve=forecast_curve(model,req)
            best=curve.iloc[0]
            st.metric("Lowest predicted ticket price",f"₹{best.predicted_price_inr:,.0f}",f"Estimated booking date: {best.buy_date}")
            st.caption("This is a model estimate, not a price currently offered by a booking platform. Occupancy is user supplied unless an authorised source provides it.")
            chart=px.line(curve.sort_values("buy_date"),x="buy_date",y="predicted_price_inr",markers=True,labels={"buy_date":"Booking date","predicted_price_inr":"Predicted price (₹)"})
            st.plotly_chart(chart,use_container_width=True)
            st.dataframe(curve,use_container_width=True,hide_index=True)
        except Exception as e: st.error(str(e))
except ValueError as e:
    st.warning(str(e))

with st.expander("Data quality and source status"):
    st.write("Sources currently supported: manual CSV import. Provider adapters for BookMyShow, PVR INOX and District are integration placeholders pending documented partner API access.")
    st.write("Keep ticket-price fee treatment consistent. Record each observation with capture time, show date, theatre, film, showtime, format and seat class. Never fabricate occupancy or label sample data as live.")
