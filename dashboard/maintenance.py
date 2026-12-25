import pandas as pd
import streamlit as st
from utils.storage import add_record,list_records
def render(turbine_id):
    st.subheader('Maintenance Log')
    st.caption('Local JSON records for single-user demonstration only.')
    with st.form('maintenance_form'):
        note=st.text_area('Inspection note')
        status=st.selectbox('Status',['Open','Investigating','Closed'])
        if st.form_submit_button('Save'):
            try:add_record(turbine_id,note,status);st.success('Saved')
            except ValueError as e:st.error(str(e))
    st.dataframe(pd.DataFrame(list_records(turbine_id)),use_container_width=True)
