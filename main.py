# © 2024 [Manohar.k]. All rights reserved.
# GitHub Repository: [https://github.com/manohar1404/QuizAutomationBot/]
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from groq import Groq
import pytesseract
from selenium.webdriver.common.action_chains import ActionChains
import re
import urllib.parse

class QuizAutomation:
    def __init__(self, api_key):
        self.client = Groq(api_key=api_key)
        self.model = "llama3-groq-70b-8192-tool-use-preview"
        self.driver = None
        self.wait_time = 1  # Configurable wait time for better control

    def init_browser(self):
        chrome_options = Options()
        chrome_options.add_argument('--start-maximized')
        self.driver = webdriver.Chrome(options=chrome_options)

    def login_to_platform(self, url, username, password):
        try:
            print("Navigating to URL...")
            self.driver.get(url)
            time.sleep(2)

            username_field = self.driver.find_element(By.ID, "j_username")
            password_field = self.driver.find_element(By.ID, "password-1")
            
            username_field.send_keys(username)
            password_field.send_keys(password)
            
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            time.sleep(3)
            
        except Exception as e:
            print(f"Login error: {str(e)}")

    def get_current_question(self):
        """Extract question and options directly from HTML elements"""
        try:
            print("\nCapturing quiz content...")
            time.sleep(3)
            
            # Get question text
            try:
                question_element = WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.ID, "questionTd"))
                )
                
                # Get text content first
                question_text = question_element.text
                
                # Find all SVG images (codecogs equations)
                svg_elements = question_element.find_elements(By.TAG_NAME, "img")
                for svg in svg_elements:
                    try:
                        src = svg.get_attribute('src')
                        if 'codecogs.com' in src:
                            # Extract the LaTeX from the URL
                            latex = src.split('image?')[-1]
                            latex = self.decode_url_latex(latex)
                            question_text = question_text + ' ' + latex
                    except:
                        continue
                
                print("\nExtracted Question Text:")
                print("-" * 50)
                print(question_text)
                print("-" * 50)
                
            except Exception as e:
                print(f"Error capturing question: {str(e)}")
                return None
            
            # Get options
            options = {}
            try:
                # Find all option containers
                option_containers = self.driver.find_elements(By.CSS_SELECTOR, "td.row-fluid label")
                
                for i, container in enumerate(option_containers, 1):
                    try:
                        # Get text content
                        option_text = container.text
                        
                        # Find SVG images in this option
                        svg_elements = container.find_elements(By.TAG_NAME, "img")
                        for svg in svg_elements:
                            try:
                                src = svg.get_attribute('src')
                                if 'codecogs.com' in src:
                                    latex = src.split('image?')[-1]
                                    latex = self.decode_url_latex(latex)
                                    option_text = option_text + ' ' + latex
                            except:
                                continue
                        
                        if option_text.strip():
                            options[f"option_{i}"] = option_text.strip()
                            
                    except Exception as e:
                        print(f"Warning: Could not get text for option {i}: {str(e)}")
                        continue
                
                print("\nExtracted Options:")
                for opt_num, opt_text in options.items():
                    print(f"{opt_num}: {opt_text}")
                print("-" * 50)
                
            except Exception as e:
                print(f"Error capturing options: {str(e)}")
                return None
            
            # Verify we have valid content
            if not question_text.strip() or not options:
                print("Invalid question or options content")
                return None
                
            return {
                "question": question_text.strip(),
                "options": options
            }
            
        except Exception as e:
            print(f"Error in get_current_question: {str(e)}")
            return None

    def select_answer(self, option_number):
        """Optimized answer selection"""
        try:
            # Find and validate radio button
            radio_buttons = self.driver.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            if not radio_buttons or not (0 < option_number <= len(radio_buttons)):
                print("Invalid option number")
                return False

            # Click radio button
            radio = radio_buttons[option_number - 1]
            self._safe_click(radio)
            
            # Find and click Save & Next button
            save_next_button = self._find_save_next_button()
            if not save_next_button:
                return False
                
            return self._safe_click(save_next_button)
            
        except Exception as e:
            print(f"Error selecting answer: {str(e)}")
            return False

    def _safe_click(self, element, max_attempts=3):
        """Safe clicking with multiple attempts and methods"""
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(self.wait_time)
        
        click_methods = [
            lambda: element.click(),
            lambda: self.driver.execute_script("arguments[0].click();", element),
            lambda: ActionChains(self.driver).move_to_element(element).click().perform()
        ]
        
        for method in click_methods:
            try:
                method()
                time.sleep(self.wait_time)
                return True
            except Exception:
                continue
                
        return False

    def _find_save_next_button(self):
        """Find the Save & Next button using multiple methods"""
        selectors = [
            "button.btn.btn-small.btn-success",
            "button.btn.btn-success.save-next-btn",
            "button.btn-success:not(.btn-review)"
        ]
        
        # Try CSS selectors
        for selector in selectors:
            elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    return element
        
        # Fallback to text content
        buttons = self.driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            if "Save & Next" in button.text and button.is_displayed() and button.is_enabled():
                return button
        
        print("Could not find Save & Next button")
        return None

    def analyze_question(self, question_data):
        """Analyze question and determine answer using AI"""
        try:
            # Prepare context based on question type
            subject_contexts = {
                "math": "You are a mathematics expert. ",
                "physics": "You are a physics expert. ",
                "chemistry": "You are a chemistry expert. ",
                "biology": "You are a biology expert. ",
                "computer": "You are a computer science expert. ",
                "general": "You are a knowledgeable expert. "
            }
            
            # Detect subject from question content
            question_text = question_data['question'].lower()
            context = subject_contexts["general"]  # Default context
            
            # Subject detection patterns
            if any(term in question_text for term in ['equation', 'integer', 'math', 'algebra', 'geometry', 'calculus']):
                context = subject_contexts["math"]
            elif any(term in question_text for term in ['force', 'energy', 'motion', 'gravity', 'physics']):
                context = subject_contexts["physics"]
            elif any(term in question_text for term in ['chemical', 'reaction', 'molecule', 'atom', 'chemistry']):
                context = subject_contexts["chemistry"]
            elif any(term in question_text for term in ['cell', 'organism', 'biology', 'gene', 'species']):
                context = subject_contexts["biology"]
            elif any(term in question_text for term in ['program', 'algorithm', 'code', 'computer', 'software']):
                context = subject_contexts["computer"]
            
            # Format options
            options_text = "\n".join([f"Option {k[-1]}: {v}" for k, v in question_data['options'].items()])
            
            # Prepare prompt
            prompt = f"{context}Please analyze this question and options:\n\nQuestion: {question_data['question']}\n\nOptions:\n{options_text}\n\n" + \
                    "Provide your answer in this format:\nOption: [number]\nConfidence: [0-1]\nReasoning: [brief explanation]"
            
            # Get AI response
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,  # Lower temperature for more consistent responses
                max_tokens=500
            )
            
            answer_text = response.choices[0].message.content
            
            # Parse response
            if "Option:" in answer_text:
                option_line = [line for line in answer_text.split('\n') if "Option:" in line][0]
                option_num = int(''.join(filter(str.isdigit, option_line)))
                
                confidence_line = [line for line in answer_text.split('\n') if "Confidence:" in line][0]
                confidence = float(''.join(filter(lambda x: x.isdigit() or x == '.', confidence_line)))
                
                return {
                    "selected_option": option_num,
                    "confidence": confidence,
                    "reasoning": answer_text
                }
            
            return None
                
        except Exception as e:
            print(f"Analysis error: {str(e)}")
            return None

    def automate_quiz(self):
        """Main quiz automation flow with multiple quiz support"""
        while True:
            try:
                print("\nStarting quiz automation...")
                start = input("Should I begin answering questions? (yes/no): ").lower()
                
                if start not in ['yes', 'y']:
                    break
                    
                # Track quiz progress
                previous_question = None
                repeat_count = 0
                max_repeats = 2
                questions_answered = 0
                    
                while True:
                    # Get and validate current question
                    current_q = self.get_current_question()
                    if not current_q:
                        print("Could not get question. Stopping current quiz.")
                        break
                    
                    # Check for quiz completion
                    if self._is_quiz_complete(current_q, previous_question, repeat_count):
                        break
                    
                    # Update tracking variables
                    if previous_question and current_q['question'] == previous_question:
                        repeat_count += 1
                    else:
                        repeat_count = 0
                        previous_question = current_q['question']
                        questions_answered += 1
                    
                    # Process question and submit answer
                    if not self._process_question(current_q):
                        break
                    
                print(f"\nQuiz completed! Total questions answered: {questions_answered}")
                
                # Ask if user wants to start another quiz
                another_quiz = input("\nWould you like to start another quiz? (yes/no): ").lower()
                if another_quiz not in ['yes', 'y']:
                    print("Exiting quiz automation.")
                    break
                
                # Wait for user to navigate to new quiz
                print("\nPlease navigate to the next quiz page.")
                input("Press Enter when you're ready to continue...")
                
            except Exception as e:
                print(f"Quiz automation error: {str(e)}")
                break

    def _is_quiz_complete(self, current_q, previous_question, repeat_count):
        """Check if the quiz is complete"""
        # Check for end markers in question text
        end_markers = ['quiz complete', 'test complete', 'all questions answered']
        if any(marker in current_q['question'].lower() for marker in end_markers):
            print("\nQuiz completion detected.")
            return True
            
        # Check for repeated questions
        if repeat_count >= 2:
            print("\nQuiz appears to be complete (same question repeated).")
            return True
            
        return False

    def _process_question(self, question_data):
        """Process a single question and submit answer"""
        try:
            # Analyze question
            analysis = self.analyze_question(question_data)
            if not analysis:
                print("Could not determine answer.")
                return False
                
            # Submit answer
            print(f"\nSelected Answer: Option {analysis['selected_option']}")
            print(f"Confidence: {analysis['confidence']:.2f}")
            
            if not self.select_answer(analysis['selected_option']):
                print("Failed to select answer.")
                return False
                
            time.sleep(self.wait_time)  # Configurable wait time
            return True
            
        except Exception as e:
            print(f"Error processing question: {str(e)}")
            return False

    def decode_url_latex(self, encoded_latex):
        """Decode LaTeX from codecogs URL"""
        try:
            # URL decode
            latex = urllib.parse.unquote(encoded_latex)
            
            # Common replacements
            replacements = {
                '%20': ' ',
                '%28': '(',
                '%29': ')',
                '%5B': '[',
                '%5D': ']',
                '%7B': '{',
                '%7D': '}',
                '%5C': '\\',
                '%25': '%',
                '%2B': '+',
                '%3D': '=',
                '%3C': '<',
                '%3E': '>',
                '%7C': '|',
                '%26': '&',
                '%24': '$'
            }
            
            for encoded, decoded in replacements.items():
                latex = latex.replace(encoded, decoded)
            
            # Convert to unicode
            return self.convert_latex_to_unicode(latex)
            
        except Exception as e:
            print(f"Error decoding LaTeX URL: {str(e)}")
            return ""

    def convert_latex_to_unicode(self, latex):
        """Convert LaTeX mathematical notation to unicode symbols"""
        try:
            # Clean MathML or LaTeX input
            latex = re.sub(r'<[^>]+>', '', latex)  # Remove XML/HTML tags
            latex = latex.replace('\\[', '').replace('\\]', '')  # Remove display math delimiters
            latex = latex.replace('\\(', '').replace('\\)', '')  # Remove inline math delimiters
            
            # Extended LaTeX to Unicode mappings
            latex_to_unicode = {
                r'\rightarrow': '→',
                r'\leftrightarrow': '↔',
                r'\neg': '¬',
                r'\wedge': '∧',
                r'\vee': '∨',
                r'\oplus': '⊕',
                r'\nand': '⊼',
                r'\nor': '⊽',
                r'\implies': '→',
                r'\iff': '↔',
                r'\equiv': '≡',
                r'\neq': '≠',
                r'\leq': '≤',
                r'\geq': '≥',
                r'\pm': '±',
                r'\times': '×',
                r'\div': '÷',
                r'\cdot': '⋅',
                r'\cup': '∪',
                r'\cap': '∩',
                r'\subset': '⊂',
                r'\supset': '⊃',
                r'\in': '∈',
                r'\notin': '∉',
                r'\emptyset': '∅',
                r'\therefore': '∴',
                r'\because': '∵',
                r'\forall': '∀',
                r'\exists': '∃',
                r'\nexists': '∄',
                r'\land': '∧',
                r'\lor': '∨',
                r'\lnot': '¬',
                r'\approx': '≈',
                r'\cong': '≅',
                r'\perp': '⊥',
                r'\parallel': '∥',
                r'\sim': '∼',
                r'\simeq': '≃',
                r'\propto': '∝',
                r'\infty': '∞',
                r'\partial': '∂',
                r'\nabla': '∇',
                r'\degree': '°',
                r'\prime': '′',
                r'\doubleprime': '″',
                r'\euro': '€',
                r'\pound': '£',
                r'\yen': '¥',
                r'\cent': '¢',
                # Add more as needed
            }
            
            result = latex
            for tex, unicode in latex_to_unicode.items():
                result = result.replace(tex, unicode)
            
            # Handle subscripts and superscripts
            result = re.sub(r'_\{(\w+)\}', r'_\1', result)  # Subscripts
            result = re.sub(r'\^\{(\w+)\}', r'^\1', result)  # Superscripts
            
            return result.strip()
            
        except Exception as e:
            print(f"Warning: LaTeX conversion error: {str(e)}")
            return latex

    def wait_for_ajax(self, timeout=10):
        """Wait for all AJAX requests to complete"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("""
                    return (typeof jQuery !== 'undefined') && 
                           (jQuery.active === 0) && 
                           (document.readyState === 'complete');
                """)
            )
        except Exception as e:
            print(f"Warning: AJAX wait timeout: {str(e)}")

    def wait_for_mathjax(self):
        """Wait for MathJax to finish rendering"""
        try:
            self.driver.execute_script("""
                return new Promise((resolve) => {
                    if (typeof MathJax !== 'undefined') {
                        MathJax.Hub.Queue(["Typeset", MathJax.Hub]);
                        MathJax.Hub.Queue(() => {
                            resolve();
                        });
                    } else {
                        resolve();
                    }
                });
            """)
            time.sleep(1)  # Small buffer for rendering
        except Exception as e:
            print(f"Warning: MathJax wait error: {str(e)}")

if __name__ == "__main__":
    # API keys
    groq_api_key = "#_replace_with_your_api_key"
    
    quiz_bot = QuizAutomation(
        api_key=groq_api_key
    )
    quiz_bot.init_browser()
    
    try:
        quiz_url = "https://grms.gardencity.university/home.htm"
        quiz_bot.login_to_platform(quiz_url, 
                                 username="#replace_with_your_username", 
                                 password="#replace_with_your_password")
        
        print("\nPlease navigate to the quiz page manually.")
        print("Once you're on the quiz page, we'll proceed with the automation.")
        
        ready = input("\nAre you ready to start answering questions? (ready/quit): ").lower()
        if ready == 'ready':
            quiz_bot.automate_quiz()
            
    except Exception as e:
        print(f"\nError during execution: {str(e)}")
    finally:
        choice = input("\nDo you want to close the browser? (yes/no): ").lower()
        if choice == 'yes':
            quiz_bot.driver.quit()
