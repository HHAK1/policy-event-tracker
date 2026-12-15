"""Read-only visualization of the local replay or streaming database."""
import streamlit as st
import pandas as pd
from storage import timeline
from analytics import summarize
from classifier import train

st.set_page_config(page_title='Policy Event Tracker', layout='wide')
st.title('Policy Event Tracker')
st.caption('Historical replay • Armenia EU accession law • not EU membership')
db=st.radio('Data source', ['demo.db','expanded.db','policy_events.db'], horizontal=True)
@st.cache_resource
def model():
    return train()
@st.fragment(run_every='3s')
def live_view():
    rows=timeline(db)
    stats=summarize(rows)
    a,b,c=st.columns(3)
    a.metric('Unique events',stats['unique_events'])
    b.metric('Political statements',stats['categories'].get('statement',0))
    gap=stats['adoption_to_force_days']
    c.metric('Adoption to effect (days)',gap if gap is not None else '—')
    if rows:
        st.dataframe(pd.DataFrame(rows,columns=['Event date','Recorded category','Title']),hide_index=True)
        st.bar_chart(pd.Series(stats['monthly'],name='Unique events'))
    else:
        st.info('No events yet. Run the producer or local demo.')
live_view()
st.subheader('Experimental text classifier')
st.caption('Trained on synthetic examples. Prediction is not source verification.')
sentence=st.text_input('Enter a political headline')
if sentence.strip():
    st.write('Predicted category:',model().predict([sentence])[0])
