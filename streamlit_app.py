import streamlit as st
import requests
import json

# Set page config
st.set_page_config(
    page_title="Student Dropout Risk Predictor",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for styling
st.markdown("""
<style>
    .low-risk {
        background: linear-gradient(120deg, #4ade80, #22c55e);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .medium-risk {
        background: linear-gradient(120deg, #fbbf24, #f59e0b);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .high-risk {
        background: linear-gradient(120deg, #ef4444, #dc2626);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .info-box {
        background: rgba(67, 97, 238, 0.1);
        border-left: 4px solid #4361ee;
        padding: 15px;
        border-radius: 0 10px 10px 0;
        margin: 10px 0;
    }
    .warning-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 0 10px 10px 0;
        margin: 10px 0;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("🎓 Student Dropout Risk Predictor")
st.markdown("Assess student dropout risk based on academic performance indicators")

# Create two columns for input and results
col1, col2 = st.columns([1, 1])

with col1:
    st.header("Student Information")
    
    # First check if GPA is provided before showing the rest of the form
    average_gpa = st.number_input(
        "Average GPA", 
        min_value=0.0, 
        max_value=10.0, 
        value=0.0,  # Changed default to 0.0 to represent no GPA
        step=0.1,
        help="Student's cumulative grade point average (0.0 if not available)"
    )
    
    if average_gpa > 0:
        # If GPA is provided, show the full form with backlogs and attendance
        with st.form(key='risk_form'):
            backlogs = st.number_input(
                "Number of Backlogs", 
                min_value=0, 
                max_value=20, 
                value=0,
                step=1,
                help="Number of subjects with backlogs/arrears"
            )
            
            attendance = st.number_input(
                "Attendance Percentage", 
                min_value=0.0, 
                max_value=100.0, 
                value=0.0,
                step=0.1,
                help="Overall attendance percentage across semesters"
            )
            
            # Submit button
            submit_button = st.form_submit_button(label='Assess Dropout Risk', 
                                                 type='primary',
                                                 use_container_width=True)
    else:
        # If GPA is not provided, show a message instead of the form
        st.info("Please enter a GPA greater than 0 to enable attendance and backlogs inputs")
        submit_button = False  # No form to submit

# API Configuration
API_BASE_URL = 'http://127.0.0.1:8000'

# Check if form was submitted
if submit_button:
    # Validate inputs according to business rules
    if average_gpa <= 0:
        st.error("GPA must be greater than 0.0")
    elif attendance < 0 or attendance > 100:
        st.error("Please enter a valid attendance percentage between 0.0 and 100.0")
    elif backlogs < 0:
        st.error("Number of backlogs cannot be negative")
    elif average_gpa > 8.0 and backlogs > 3:
        st.error("It is unlikely for a student with a high GPA (>8.0) to have more than 3 backlogs. Please verify the data.")
    elif average_gpa > 9.0 and backlogs > 1:
        st.error("It is very unlikely for a student with an excellent GPA (>9.0) to have more than 1 backlog. Please verify the data.")
    elif average_gpa > 7.0 and backlogs > 5:
        st.error("It is unlikely for a student with a good GPA (>7.0) to have more than 5 backlogs. Please verify the data.")
    else:
        # Show loading spinner
        with st.spinner('Analyzing student data...'):
            try:
                # Prepare the data for API call
                student_data = {
                    "average_gpa": float(average_gpa),
                    "backlogs": float(backlogs),
                    "attendance_": float(attendance)
                }
                
                # Call the API
                response = requests.post(f"{API_BASE_URL}/predict", 
                                       json=student_data,
                                       headers={"Content-Type": "application/json"})
                
                if response.status_code == 200:
                    result = response.json()
                    
                    with col2:
                        # Display results based on risk level
                        if result["risk_level"] == "Low Risk":
                            st.markdown('<div class="low-risk">', unsafe_allow_html=True)
                            st.subheader("✅ Low Risk")
                            st.markdown("Student shows strong academic performance with minimal risk factors.")
                            
                            # Display probability as a metric
                            st.metric(label="Risk Probability", value=f"{result['probability']*100:.1f}%")
                            
                            # Create a progress bar for risk probability
                            st.progress(float(result['probability']))
                            
                            st.markdown("### 🟢 Recommended Action:")
                            st.markdown("Continue current study habits and engagement. Schedule regular check-ins to maintain performance.")
                            
                        elif result["risk_level"] == "Medium Risk":
                            st.markdown('<div class="medium-risk">', unsafe_allow_html=True)
                            st.subheader("⚠️ Medium Risk")
                            st.markdown("Student shows some academic challenges requiring attention and support.")
                            
                            # Display probability as a metric
                            st.metric(label="Risk Probability", value=f"{result['probability']*100:.1f}%")
                            
                            # Create a progress bar for risk probability
                            st.progress(float(result['probability']))
                            
                            st.markdown("### 🟡 Recommended Action:")
                            st.markdown("Increase academic monitoring, provide tutoring support, and schedule regular meetings with academic advisors.")
                            
                        else:  # High Risk
                            st.markdown('<div class="high-risk">', unsafe_allow_html=True)
                            st.subheader("🔴 High Risk")
                            st.markdown("Student faces significant academic difficulties requiring immediate intervention.")
                            
                            # Display probability as a metric
                            st.metric(label="Risk Probability", value=f"{result['probability']*100:.1f}%")
                            
                            # Create a progress bar for risk probability
                            st.progress(float(result['probability']))
                            
                            st.markdown("### 🔴 Recommended Action:")
                            st.markdown("Implement intensive support program, assign academic mentor, and schedule weekly progress reviews.")
                            
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Calculate and display individual risk factors
                        st.subheader("Risk Factors Breakdown")
                        
                        # Attendance risk
                        if attendance < 60:
                            attendance_risk = "High"
                        elif attendance < 70:
                            attendance_risk = "Medium" 
                        elif attendance < 80:
                            attendance_risk = "Low"
                        elif attendance < 90:
                            attendance_risk = "Minimal"
                        else:
                            attendance_risk = "None"
                        
                        # Backlog risk
                        if backlogs > 2:
                            backlog_risk = "High"
                        elif backlogs == 2:
                            backlog_risk = "Medium"
                        elif backlogs == 1:
                            backlog_risk = "Low"
                        else:
                            backlog_risk = "None"
                        
                        # GPA risk
                        if average_gpa < 6.0:
                            gpa_risk = "High"
                        elif average_gpa < 6.5:
                            gpa_risk = "Medium"
                        elif average_gpa < 7.0:
                            gpa_risk = "Low"
                        elif average_gpa < 7.5:
                            gpa_risk = "Minimal"
                        else:
                            gpa_risk = "None"
                        
                        risk_data = {
                            "Attendance Risk": attendance_risk,
                            "Backlog Risk": backlog_risk,
                            "GPA Risk": gpa_risk
                        }
                        
                        for factor, level in risk_data.items():
                            st.markdown(f"**{factor}**: {level}")
                
                else:
                    st.error(f"API Error: {response.status_code} - {response.text}")
                    
            except requests.exceptions.ConnectionError:
                st.error("Error connecting to the prediction service. Please make sure the API server is running at http://127.0.0.1:8000")
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

# Sidebar with additional information
with st.sidebar:
    st.header("ℹ️ About This Tool")
    st.markdown("""
    This predictor analyzes three key academic indicators to assess student dropout risk:
    """)
    
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.markdown("**GPA Performance:** Academic achievement indicator")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.markdown("**Backlogs:** Academic difficulties indicator")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.markdown("**Attendance:** Engagement and commitment indicator")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.header("⚠️ Validation Rules")
    st.markdown("""
    The following validation rules apply:
    """)
    
    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
    st.markdown("**GPA Required:** Attendance and backlogs inputs are disabled until GPA is entered")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
    st.markdown("**GPA-Backlog Consistency:** High GPA with many backlogs is flagged for review")
    st.markdown("  - GPA > 9.0 with > 1 backlog: Flagged")
    st.markdown("  - GPA > 8.0 with > 3 backlogs: Flagged")
    st.markdown("  - GPA > 7.0 with > 5 backlogs: Flagged")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.header("⚖️ How Risk Is Calculated")
    st.markdown("""
    Risk is determined by weighted scoring of three factors:
    - **40%** Attendance
    - **30%** Backlogs  
    - **30%** GPA
    """)
    
    st.header("📚 Understanding Risk Levels")
    st.markdown("""
    - **Low Risk** (Score < 0.25): Stable academic performance, regular attendance
    - **Medium Risk** (Score 0.25-0.64): Some academic challenges, may need support
    - **High Risk** (Score ≥ 0.65): Significant academic difficulties, immediate intervention needed
    """)

# Footer
st.markdown("---")
st.markdown("© 2023 Student Dropout Risk Predictor | Educational Analytics Tool")