import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import requests
import json

# ========== MISTRAL 7B OPENROUTER INTEGRATION ==========

def get_ai_response(user_input, business_context=""):
    """Get AI response using OpenRouter's free Mistral 7B API"""
    
    # Get API key from session state or sidebar
    if 'openrouter_api_key' not in st.session_state:
        st.session_state.openrouter_api_key = ""
    
    api_key = st.session_state.openrouter_api_key
    
    if not api_key:
        return "🔑 Please enter your OpenRouter API key in the sidebar to use AI features. Get a free key at: https://openrouter.ai/"

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://your-business-advisor.com",  # Optional but recommended
        "X-Title": "Business Data Advisor"  # Optional but recommended
    }
    
    system_prompt = f"""You are an expert business data consultant specializing in helping small businesses with data collection and analysis. Your goal is to provide practical, actionable advice for data-driven decision making.

Business Context: {business_context}

Key Focus Areas:
- Simple, implementable data collection strategies
- Identifying key metrics for business growth
- Data quality improvement techniques
- Scaling decisions based on data insights
- Industry-specific best practices

Provide clear, specific advice that a small business owner can implement immediately. Format your response in clear sections with bullet points and emojis for readability."""

    data = {
        "model": "mistralai/mistral-7b-instruct:free",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        "temperature": 0.7,
        "max_tokens": 1500
    }
    
    try:
        with st.spinner("🤖 AI is generating your personalized plan..."):
            response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            error_msg = f"API Error (Status {response.status_code}): "
            try:
                error_detail = response.json().get('error', {}).get('message', 'Unknown error')
                error_msg += error_detail
            except:
                error_msg += response.text
            return error_msg
            
    except requests.exceptions.Timeout:
        return "⏰ Request timeout. Please try again."
    except Exception as e:
        return f"❌ Error: {str(e)}"

# ========== ENHANCED CHATBOT FUNCTIONS WITH AI ==========

def initialize_chatbot():
    """Initialize the chatbot session state"""
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    if 'chat_step' not in st.session_state:
        st.session_state.chat_step = 0
    if 'business_info' not in st.session_state:
        st.session_state.business_info = {}

def display_chat_history():
    """Display the entire chat history"""
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

def add_message(role, content):
    """Add a message to the chat history"""
    st.session_state.chat_messages.append({"role": role, "content": content})

def run_simple_chatbot():
    """Main chatbot function"""
    # Initialize if needed
    initialize_chatbot()
    
    # Display chat history
    display_chat_history()
    
    # Simple step-based logic
    if st.session_state.chat_step == 0:
        show_welcome_step()
    elif st.session_state.chat_step == 1:
        show_business_type_step()
    elif st.session_state.chat_step == 2:
        show_data_assessment_step()
    elif st.session_state.chat_step == 3:
        show_action_plan_step()

def show_welcome_step():
    """Step 0: Welcome message"""
    if not st.session_state.chat_messages:
        welcome_msg = """Hello! I'm your AI Data Collection Advisor. 

I'll help you set up the right data collection practices for your business using AI-powered insights to make better decisions about scaling.

Let's start with understanding your business..."""
        add_message("assistant", welcome_msg)
        st.rerun()
    
    # After welcome, automatically move to next step
    st.session_state.chat_step = 1
    st.rerun()

def show_business_type_step():
    """Step 1: Ask about business type"""
    # Check if we've already asked this question
    if len(st.session_state.chat_messages) == 1:  # Only welcome message so far
        question = "What industry is your business in?"
        add_message("assistant", question)
        st.rerun()
    
    # Get user response via chat input
    user_input = st.chat_input("Type your industry here...")
    
    if user_input:
        # Save user's response
        add_message("user", user_input)
        st.session_state.business_info['industry'] = user_input
        
        # Ask next question
        next_question = f"Great! {user_input} businesses have specific data needs. How many customers do you serve monthly?"
        add_message("assistant", next_question)
        st.session_state.chat_step = 2
        st.rerun()

def show_data_assessment_step():
    """Step 2: Assess current data practices"""
    # Check if we need to ask about customer count
    if 'customer_count' not in st.session_state.business_info:
        # We're waiting for customer count answer
        user_input = st.chat_input("Enter approximate number...")
        
        if user_input:
            add_message("user", user_input)
            st.session_state.business_info['customer_count'] = user_input
            
            # Enhanced data challenge question
            data_question = """🤔 Now, what's your biggest challenge with data right now?

Common issues I can help with:
• **Data fragmentation** - info scattered across spreadsheets, apps, notebooks
• **Marketing attribution** - not knowing which channels drive results  
• **Inventory management** - stockouts or overstocking
• **Time constraints** - too busy to analyze data
• **Inconsistent data** - team members record info differently
• **Revenue tracking** - sales numbers don't match bank deposits

Tell me about your specific challenge..."""
            add_message("assistant", data_question)
            st.rerun()
    
    else:
        # We're waiting for data challenge answer
        user_input = st.chat_input("Describe your data challenge...")
        
        if user_input:
            add_message("user", user_input)
            st.session_state.business_info['data_challenge'] = user_input
            st.session_state.chat_step = 3
            st.rerun()

def show_action_plan_step():
    """Step 3: Show AI-powered personalized action plan"""
    if 'action_shown' not in st.session_state.business_info:
        # Generate personalized advice using Mistral 7B
        industry = st.session_state.business_info.get('industry', 'your industry')
        challenge = st.session_state.business_info.get('data_challenge', 'your challenge')
        customer_count = st.session_state.business_info.get('customer_count', 'unknown')
        
        # Create business context for the AI
        business_context = f"""
        Industry: {industry}
        Monthly Customers: {customer_count}
        Main Data Challenge: {challenge}
        Business Stage: Small business considering scaling decisions
        """
        
        # AI-generated action plan
        ai_prompt = f"""Create a comprehensive, actionable data collection and analysis plan for a {industry} business serving approximately {customer_count} monthly customers.

Their main data challenge is: {challenge}

Please provide:
1. IMMEDIATE ACTIONS (first week) - specific, easy-to-implement steps
2. KEY METRICS TO TRACK - the most important 3-5 metrics for their business type
3. TOOLS & SYSTEMS - recommended free/affordable tools
4. SCALING INDICATORS - what data will tell them when they're ready to scale
5. COMMON PITFALLS TO AVOID - specific to their industry and challenge

Make it practical and tailored to a small business owner with limited time."""
        
        ai_response = get_ai_response(ai_prompt, business_context)
        
        # Format the AI response nicely
        formatted_response = f"""## 🚀 Your AI-Powered Data Collection Action Plan

**Business Profile:**
- **Industry:** {industry}
- **Monthly Customers:** {customer_count}
- **Main Challenge:** {challenge}

---

{ai_response}

---
*🤖 This personalized plan was generated using Mistral 7B AI based on your specific business context.*"""
        
        add_message("assistant", formatted_response)
        st.session_state.business_info['action_shown'] = True
        st.rerun()
    
    # Offer template download
    st.write("---")
    st.write("### 💾 AI-Recommended Data Template")
    
    # Create enhanced template based on business info
    template_data = create_enhanced_template(st.session_state.business_info)
    st.dataframe(template_data)
    
    csv = template_data.to_csv(index=False)
    st.download_button(
        "📥 Download Your Custom Data Template",
        data=csv,
        file_name=f"{st.session_state.business_info.get('industry', 'business')}_data_template.csv",
        mime="text/csv"
    )
    
    # AI follow-up questions
    st.write("---")
    st.write("### ❓ Ask AI Follow-up Questions")
    
    follow_up_question = st.chat_input("Ask about implementation, metrics, or scaling...")
    if follow_up_question:
        add_message("user", follow_up_question)
        
        business_context = f"""
        Industry: {st.session_state.business_info.get('industry', '')}
        Challenge: {st.session_state.business_info.get('data_challenge', '')}
        Customer Count: {st.session_state.business_info.get('customer_count', '')}
        Previous Plan: Already provided initial data collection strategy
        """
        
        ai_response = get_ai_response(follow_up_question, business_context)
        add_message("assistant", ai_response)
        st.rerun()
    
    # Restart option
    if st.button("🔄 Start New Conversation"):
        st.session_state.chat_messages = []
        st.session_state.chat_step = 0
        st.session_state.business_info = {}
        st.rerun()

def create_enhanced_template(business_info):
    """Create an enhanced data template based on business type and common challenges"""
    industry = business_info.get('industry', 'general').lower()
    challenge = business_info.get('data_challenge', '').lower()
    
    # Base template for different industries
    if 'ecom' in industry or 'online' in industry or 'shop' in industry:
        base_data = {
            'date': ['2024-01-15', '2024-01-16', '2024-01-17'],
            'customer_email': ['customer1@email.com', 'customer2@email.com', 'customer3@email.com'],
            'product_category': ['Electronics', 'Clothing', 'Electronics'],
            'product_name': ['Wireless Headphones', 'Summer T-Shirt', 'Phone Case'],
            'sale_amount': [99.99, 29.99, 19.99],
            'acquisition_source': ['Google Ads', 'Instagram', 'Email Campaign'],
            'customer_location': ['New York', 'California', 'Texas']
        }
    elif 'service' in industry or 'consult' in industry:
        base_data = {
            'date': ['2024-01-15', '2024-01-16', '2024-01-17'],
            'client_id': ['CL001', 'CL002', 'CL003'],
            'service_type': ['Strategy Session', 'Implementation', 'Ongoing Support'],
            'service_hours': [2, 8, 4],
            'revenue': [300, 1200, 600],
            'client_source': ['Referral', 'LinkedIn', 'Website'],
            'client_industry': ['Technology', 'Healthcare', 'Education']
        }
    else:
        base_data = {
            'date': ['2024-01-15', '2024-01-16', '2024-01-17'],
            'customer_id': ['C001', 'C002', 'C003'],
            'transaction_type': ['Product Sale', 'Service', 'Product Sale'],
            'amount': [150, 500, 75],
            'customer_type': ['New', 'Returning', 'New'],
            'acquisition_channel': ['Walk-in', 'Referral', 'Online'],
            'payment_method': ['Credit Card', 'Bank Transfer', 'Cash']
        }
    
    # Add challenge-specific columns
    if 'inventory' in challenge or 'stock' in challenge:
        base_data['starting_inventory'] = [100, 50, 200]
        base_data['ending_inventory'] = [95, 48, 198]
        base_data['reorder_level'] = [20, 10, 30]
    
    if 'market' in challenge or 'ad' in challenge:
        base_data['ad_spend'] = [25.00, 15.00, 10.00]
        base_data['campaign_name'] = ['Winter Sale', 'New Launch', 'Newsletter']
        base_data['conversion_rate'] = ['3.2%', '4.1%', '2.8%']
    
    return pd.DataFrame(base_data)

# ========== YOUR EXISTING ANALYSIS FUNCTIONS ==========

def load_data(file):
    """Load data from different file formats"""
    try:
        file_extension = file.name.split('.')[-1].lower()

        if file_extension == 'csv':
            df = pd.read_csv(file)
        elif file_extension in ['xls', 'xlsx']:
            df = pd.read_excel(file)
        elif file_extension == 'json':
            df = pd.read_json(file)
        else:
            st.error("Unsupported file format. Please upload CSV, Excel, or JSON file.")
            return None

        return df
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def clean_data(df):
    """Clean and prepare data"""
    # Convert string numbers to float where possible
    for column in df.columns:
        if df[column].dtype == 'object':
            # Try to convert to numeric, if fails keep as categorical
            try:
                numeric_values = pd.to_numeric(df[column], errors='coerce')
                # Only convert if most values are numeric (>50%)
                if numeric_values.notna().sum() / len(numeric_values) > 0.5:
                    df[column] = numeric_values
            except:
                continue

    return df

def handle_null_values(df, method, custom_value=None):
    """Handle null values in the dataframe"""
    if method == "Mean":
        df.fillna(df.mean(), inplace=True)
    elif method == "Median":
        df.fillna(df.median(), inplace=True)
    elif method == "Mode":
        df.fillna(df.mode().iloc[0], inplace=True)
    elif method == "Custom Value" and custom_value is not None:
        df.fillna(custom_value, inplace=True)
    return df

def get_numeric_columns(df):
    """Get list of numeric columns"""
    return df.select_dtypes(include=[np.number]).columns.tolist()

def get_categorical_columns(df):
    """Get list of categorical columns"""
    return df.select_dtypes(exclude=[np.number]).columns.tolist()

def prepare_categorical_plot_data(df, x_column, y_column, aggregation='mean'):
    """Prepare data for categorical plots by aggregating numerical values"""
    if df[x_column].dtype == 'object' and df[y_column].dtype != 'object':
        # Aggregate numerical values for each category
        if aggregation == 'mean':
            agg_df = df.groupby(x_column)[y_column].mean().reset_index()
        elif aggregation == 'sum':
            agg_df = df.groupby(x_column)[y_column].sum().reset_index()
        elif aggregation == 'count':
            agg_df = df.groupby(x_column)[y_column].count().reset_index()
        return agg_df
    return df

def create_visualization(df, chart_type, x_column, y_column, color_column=None, aggregation='mean'):
    """Create different types of visualizations"""
    try:
        # Prepare data based on column types
        if x_column and y_column:  # For plots requiring both x and y
            plot_df = prepare_categorical_plot_data(df, x_column, y_column, aggregation)
        else:  # For plots requiring only one variable (like histograms)
            plot_df = df

        if chart_type == "Scatter Plot":
            fig = px.scatter(plot_df, x=x_column, y=y_column, color=color_column,
                           title=f"{x_column} vs {y_column}")

        elif chart_type == "Line Plot":
            fig = px.line(plot_df, x=x_column, y=y_column, color=color_column,
                         title=f"{x_column} vs {y_column}")

        elif chart_type == "Bar Plot":
            fig = px.bar(plot_df, x=x_column, y=y_column, color=color_column,
                        title=f"{x_column} vs {y_column}")

        elif chart_type == "Box Plot":
            fig = px.box(df, x=x_column, y=y_column, color=color_column,
                        title=f"Box Plot of {y_column} by {x_column}")

        elif chart_type == "Histogram":
            fig = px.histogram(df, x=x_column, color=color_column,
                             title=f"Histogram of {x_column}")

        elif chart_type == "Pie Chart":
            # For pie charts, always aggregate the values
            agg_df = df.groupby(x_column)[y_column].sum().reset_index()
            fig = px.pie(agg_df, values=y_column, names=x_column,
                        title=f"Pie Chart of {y_column} by {x_column}")

        elif chart_type == "Count Plot":
            # Count plot for categorical variables
            count_df = df[x_column].value_counts().reset_index()
            count_df.columns = [x_column, 'count']
            fig = px.bar(count_df, x=x_column, y='count',
                        title=f"Count Plot of {x_column}")

        # Update layout
        fig.update_layout(
            template="plotly_white",
            xaxis_title=x_column,
            yaxis_title=y_column if y_column else "Count",
            xaxis={'categoryorder':'total descending'} if df[x_column].dtype == 'object' else None
        )

        # Rotate x-axis labels if categorical
        if df[x_column].dtype == 'object':
            fig.update_xaxes(tickangle=45)

        return fig
    except Exception as e:
        st.error(f"Error creating visualization: {str(e)}")
        return None

def show_data_insights(df):
    """Show basic data insights"""
    st.subheader("Data Insights")

    # Basic information
    st.write("Dataset Shape:", df.shape)

    # Data types
    st.write("Data Types:")
    st.write(df.dtypes)

    # Summary statistics for numeric columns
    numeric_cols = get_numeric_columns(df)
    if numeric_cols:
        st.write("Summary Statistics (Numeric Columns):")
        st.write(df[numeric_cols].describe())

    # Categorical columns analysis
    categorical_cols = get_categorical_columns(df)
    if categorical_cols:
        st.write("Categorical Columns Analysis:")
        for col in categorical_cols:
            st.write(f"\nUnique values in {col}:")
            st.write(df[col].value_counts().head())

    # Missing values
    st.write("Missing Values:")
    st.write(df.isnull().sum())

def main():
    st.set_page_config(page_title="AI Business Data Advisor", layout="wide")
    
    # === ENHANCED SIDEBAR WITH CLEARER API KEY SETUP ===
    st.sidebar.title("🚀 Navigation")
    app_mode = st.sidebar.radio(
        "Choose Mode:",
        ["Data Collection Advisor", "Data Analysis Dashboard"]
    )
    
    # AI Configuration Section - MORE PROMINENT
    st.sidebar.write("---")
    st.sidebar.header("🔑 AI Setup Required")
    
    st.sidebar.info("""
    **To use AI features:**
    1. Get FREE API key from: **https://openrouter.ai/**
    2. Create account → Go to Keys → Create Key
    3. Paste your key below
    """)
    
    api_key = st.sidebar.text_input(
        "**Your OpenRouter API Key**",
        value=st.session_state.get('openrouter_api_key', ''),
        type="password",
        placeholder="Paste your API key here...",
        help="Get free key from https://openrouter.ai/"
    )
    
    # Save API key when entered
    if api_key and api_key != st.session_state.get('openrouter_api_key', ''):
        st.session_state.openrouter_api_key = api_key
        st.sidebar.success("✅ API key saved successfully!")
    
    # Show API key status
    if st.session_state.get('openrouter_api_key'):
        st.sidebar.success("**Status:** ✅ AI Features ENABLED")
    else:
        st.sidebar.error("**Status:** ❌ AI Features DISABLED")
        st.sidebar.warning("Please enter your API key above to enable AI chatbot")
    
    st.sidebar.write("---")
    
    if app_mode == "Data Collection Advisor":
        run_simple_chatbot()
    else:
        # === YOUR EXISTING ORIGINAL CODE ===
        st.title("Interactive Data Analysis Tool")
        st.write("Upload your data file (CSV, Excel, or JSON) to analyze and visualize patterns")

        # File upload
        uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx', 'xls', 'json'])

        if uploaded_file is not None:
            # Load and clean data
            df = load_data(uploaded_file)

            if df is not None:
                df = clean_data(df)

                # Show raw data
                st.subheader("Raw Data Preview")
                st.write(df.head())

                # Data insights
                show_data_insights(df)

                # Data cleaning options
                st.subheader("Data Cleaning")
                st.write("Number of Null Values in Each Column:")
                st.write(df.isnull().sum())

                null_method = st.selectbox("Handle Null Values", ["None", "Mean", "Median", "Mode", "Custom Value"])
                if null_method == "Custom Value":
                    custom_value = st.text_input("Enter custom value")
                else:
                    custom_value = None
                if st.button("Apply Null Handling"):
                    df = handle_null_values(df, null_method, custom_value)
                    st.write("Null values handled successfully!")

                # Visualization options
                st.subheader("Data Visualization")

                col1, col2, col3 = st.columns(3)

                with col1:
                    chart_type = st.selectbox(
                        "Select Chart Type",
                        ["Bar Plot", "Scatter Plot", "Line Plot", "Box Plot",
                         "Histogram", "Pie Chart", "Count Plot"]
                    )

                with col2:
                    numeric_columns = get_numeric_columns(df)
                    categorical_columns = get_categorical_columns(df)
                    all_columns = df.columns.tolist()

                    if chart_type == "Count Plot":
                        x_column = st.selectbox("Select Category", categorical_columns)
                        y_column = None
                    elif chart_type == "Histogram":
                        x_column = st.selectbox("Select Column", all_columns)
                        y_column = None
                    else:
                        x_column = st.selectbox("Select X-axis", all_columns)
                        if chart_type == "Pie Chart":
                            y_column = st.selectbox("Select Values", numeric_columns)
                        else:
                            y_column = st.selectbox("Select Y-axis", numeric_columns)

                with col3:
                    if chart_type not in ["Pie Chart", "Count Plot"]:
                        color_column = st.selectbox("Select Color Column (optional)",
                                                  ["None"] + categorical_columns)
                        color_column = None if color_column == "None" else color_column

                        if x_column in categorical_columns and y_column in numeric_columns:
                            aggregation = st.selectbox(
                                "Select Aggregation Method",
                                ["mean", "sum", "count"],
                                help="How to aggregate numerical values for each category"
                            )
                        else:
                            aggregation = "mean"
                    else:
                        color_column = None
                        aggregation = "sum"

                # Create and display visualization
                fig = create_visualization(df, chart_type, x_column, y_column,
                                        color_column, aggregation)

                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True)

                # Data filtering
                st.subheader("Data Filtering")

                # Column selection
                selected_columns = st.multiselect(
                    "Select columns to display",
                    df.columns.tolist(),
                    default=df.columns.tolist()
                )

                # Text search
                search_term = st.text_input("Search in data")

                # Filter data based on selection and search
                filtered_df = df[selected_columns]
                if search_term:
                    filtered_df = filtered_df[
                        filtered_df.astype(str).apply(
                            lambda x: x.str.contains(search_term, case=False)
                        ).any(axis=1)
                    ]

                # Show filtered data
                st.write("Filtered Data:")
                st.write(filtered_df)

                # Download filtered data
                st.download_button(
                    label="Download filtered data as CSV",
                    data=filtered_df.to_csv(index=False).encode('utf-8'),
                    file_name='filtered_data.csv',
                    mime='text/csv',
                )

if __name__ == "__main__":
    main()