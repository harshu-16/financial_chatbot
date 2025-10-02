from flask import Flask, render_template, request, jsonify
import pandas as pd
import os

app = Flask(__name__)

class FinancialChatbot:
    def __init__(self):
        self.create_sample_data()
        self.prepare_data()
        self.setup_predefined_queries()
    
    def create_sample_data(self):
        """Create sample financial data matching your analysis"""
        data = {
            'company': ['Microsoft', 'Microsoft', 'Microsoft', 'Tesla', 'Tesla', 'Tesla', 'Apple', 'Apple', 'Apple'],
            'year': [2023, 2022, 2021, 2023, 2022, 2021, 2023, 2022, 2021],
            'totalrevenue': [211915, 198270, 168088, 97690, 96773, 81462, 110543, 133151, 104038],
            'netincome': [72361, 72738, 61271, 7153, 14974, 12587, 96995, 99803, 94680],
            'totalassets': [411976, 364840, 249672, 122070, 106618, 104326, 143566, 135405, 100544],
            'operatingcashflow': [87582, 89035, 76740, 14923, 13256, 14724, 54847, 51345, 43887]
        }
        self.df = pd.DataFrame(data)
    
    def prepare_data(self):
        """Calculate growth metrics and prepare data for chatbot responses"""
        self.df['Revenue Growth (%)'] = self.df.groupby('company')['totalrevenue'].pct_change() * 100
        self.df['Net Income Growth (%)'] = self.df.groupby('company')['netincome'].pct_change() * 100
        self.df['Total Assets Growth (%)'] = self.df.groupby('company')['totalassets'].pct_change() * 100
        self.df['Operating Cash Flow Growth (%)'] = self.df.groupby('company')['operatingcashflow'].pct_change() * 100
        
        self.companies_data = {}
        for company in self.df['company'].unique():
            company_data = self.df[self.df['company'] == company].to_dict('records')
            self.companies_data[company] = company_data
    
    def setup_predefined_queries(self):
        """Define the mapping between queries and response functions"""
        self.queries = {
            "revenue": self.get_revenue_info,
            "net income": self.get_net_income_info,
            "assets": self.get_assets_info,
            "cash flow": self.get_cash_flow_info,
            "growth": self.get_growth_overview,
            "compare revenue": self.compare_revenue,
            "compare growth": self.compare_growth,
            "best performer": self.get_best_performer,
            "trend": self.get_trend_analysis,
            "performance": self.get_performance_summary,
            "help": self.get_help_response
        }
    
    def format_currency(self, amount):
        if abs(amount) >= 1000:
            return f"${amount/1000:.1f}B"
        return f"${amount:.0f}M"
    
    def format_percentage(self, value):
        if pd.isna(value):
            return "N/A"
        return f"{value:+.1f}%"
    
    def get_company_data(self, company, year=2023):
        for data in self.companies_data.get(company, []):
            if data['year'] == year:
                return data
        return None
    
    def get_revenue_info(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            data_2022 = self.get_company_data(company, 2022)
            if data_2023 and data_2022:
                growth = data_2023.get('Revenue Growth (%)', 0)
                return f"{company}'s 2023 revenue was {self.format_currency(data_2023['totalrevenue'])}, " \
                       f"{'increased' if growth > 0 else 'decreased'} by {self.format_percentage(growth)} from 2022."
        
        responses = []
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data:
                responses.append(f"{comp}: {self.format_currency(data['totalrevenue'])}")
        return "2023 Revenues:<br>" + "<br>".join(responses)
    
    def get_net_income_info(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            if data_2023:
                return f"{company}'s 2023 net income was {self.format_currency(data_2023['netincome'])}."
        
        responses = []
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data:
                responses.append(f"{comp}: {self.format_currency(data['netincome'])}")
        return "2023 Net Income:<br>" + "<br>".join(responses)
    
    def get_growth_overview(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            if data_2023:
                revenue_growth = data_2023.get('Revenue Growth (%)', 0)
                income_growth = data_2023.get('Net Income Growth (%)', 0)
                return f"{company} 2022-2023 Growth:<br>Revenue: {self.format_percentage(revenue_growth)}<br>" \
                       f"Net Income: {self.format_percentage(income_growth)}"
        
        responses = []
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data:
                growth = data.get('Revenue Growth (%)', 0)
                responses.append(f"{comp}: {self.format_percentage(growth)}")
        return "2022-2023 Revenue Growth:<br>" + "<br>".join(responses)
    
    def compare_revenue(self, company=None):
        revenues = {}
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data:
                revenues[comp] = data['totalrevenue']
        
        if revenues:
            highest_company = max(revenues, key=revenues.get)
            lowest_company = min(revenues, key=revenues.get)
            return f"Revenue Comparison (2023):<br>" \
                   f"Highest: {highest_company} ({self.format_currency(revenues[highest_company])})<br>" \
                   f"Lowest: {lowest_company} ({self.format_currency(revenues[lowest_company])})"
        return "Unable to compare revenues."
    
    def compare_growth(self, company=None):
        growth_rates = {}
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data and not pd.isna(data.get('Revenue Growth (%)')):
                growth_rates[comp] = data['Revenue Growth (%)']
        
        if growth_rates:
            response = "Revenue Growth Comparison (2022-2023):<br>"
            for company, growth in growth_rates.items():
                response += f"{company}: {self.format_percentage(growth)}<br>"
            return response
        return "Unable to compare growth rates."
    
    def get_best_performer(self, company=None):
        performances = {}
        for comp in ['Microsoft', 'Tesla', 'Apple']:
            data = self.get_company_data(comp, 2023)
            if data and not pd.isna(data.get('Revenue Growth (%)')):
                performances[comp] = data['Revenue Growth (%)']
        
        if performances:
            best_company = max(performances, key=performances.get)
            return f"The best revenue growth performer in 2023 was {best_company} " \
                   f"with {self.format_percentage(performances[best_company])} growth."
        return "Unable to determine best performer."
    
    def get_trend_analysis(self, company=None):
        if company:
            trend_data = []
            for year in [2021, 2022, 2023]:
                data = self.get_company_data(company, year)
                if data:
                    trend_data.append(f"{year}: {self.format_currency(data['totalrevenue'])}")
            if trend_data:
                return f"{company} Revenue Trend (2021-2023):<br>" + "<br>".join(trend_data)
        
        return "Please specify a company for trend analysis (Microsoft, Tesla, or Apple)."
    
    def get_performance_summary(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            if data_2023:
                return f"{company} 2023 Performance Summary:<br>" \
                       f"• Revenue: {self.format_currency(data_2023['totalrevenue'])}<br>" \
                       f"• Net Income: {self.format_currency(data_2023['netincome'])}<br>" \
                       f"• Total Assets: {self.format_currency(data_2023['totalassets'])}<br>" \
                       f"• Operating Cash Flow: {self.format_currency(data_2023['operatingcashflow'])}"
        
        return "Please specify a company for performance summary."
    
    def get_assets_info(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            if data_2023:
                return f"{company}'s total assets in 2023: {self.format_currency(data_2023['totalassets'])}"
        return "Please specify a company for assets information."
    
    def get_cash_flow_info(self, company=None):
        if company:
            data_2023 = self.get_company_data(company, 2023)
            if data_2023:
                return f"{company}'s operating cash flow in 2023: {self.format_currency(data_2023['operatingcashflow'])}"
        return "Please specify a company for cash flow information."
    
    def get_help_response(self, company=None):
        help_text = """
🤖 <strong>Financial Analysis Chatbot Help</strong><br><br>
I can help you with financial information about Microsoft, Tesla, and Apple.<br><br>

📊 <strong>Company Financials:</strong><br>
• "What is Microsoft's revenue?"<br>
• "Show me Tesla's net income"<br>
• "What are Apple's assets?"<br>
• "Microsoft cash flow"<br><br>

📈 <strong>Growth & Performance:</strong><br>
• "Microsoft growth"<br>
• "Compare revenue"<br>
• "Best performer"<br>
• "Apple performance summary"<br><br>

📅 <strong>Trend Analysis:</strong><br>
• "Tesla trend"<br>
• "Microsoft performance over time"<br><br>

💡 <strong>Examples to try:</strong><br>
• "Microsoft revenue 2023"<br>
• "Compare growth"<br>
• "Apple performance"<br>
• "Best performer"<br>
• "help"<br>
        """
        return help_text
    
    def process_query(self, user_input):
        user_input = user_input.lower().strip()
        
        if user_input in ['quit', 'exit', 'bye']:
            return "Thank you for using the Financial Analysis Chatbot!"
        
        company = None
        for comp in ['microsoft', 'tesla', 'apple']:
            if comp in user_input:
                company = comp.capitalize()
                break
        
        query_text = user_input
        if company:
            query_text = query_text.replace(company.lower(), '').strip()
        
        for query_key, response_func in self.queries.items():
            if query_key in query_text:
                try:
                    return response_func(company)
                except Exception as e:
                    return f"Error processing your query: {str(e)}"
        
        return self.get_help_response()

# Initialize chatbot
chatbot = FinancialChatbot()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json['message']
    bot_response = chatbot.process_query(user_message)
    return jsonify({'response': bot_response})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)