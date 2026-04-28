"""
Utility functions for the car fault diagnosis system
"""
import os
from typing import Dict, List, Tuple
from difflib import SequenceMatcher

def create_directories(dirs: List[str]) -> None:
    """
    Create multiple directories if they don't exist.
    
    Args:
        dirs: List of directory paths
    """
    for directory in dirs:
        os.makedirs(directory, exist_ok=True)

def format_symptom_name(symptom: str) -> str:
    """
    Format symptom name for display.
    
    Args:
        symptom: Raw symptom name (with underscores)
        
    Returns:
        Formatted symptom name (title case with spaces)
    """
    return symptom.replace('_', ' ').title()

def find_similar_symptom(user_input: str, available_symptoms: Dict[str, str], 
                        threshold: float = 0.5) -> Tuple[str, float]:
    """
    Find the most similar predefined symptom to user input using fuzzy matching.
    
    Args:
        user_input: User-entered symptom text
        available_symptoms: Dictionary of available symptoms
        threshold: Minimum similarity score (0-1) to consider a match
        
    Returns:
        Tuple of (best_match_key, similarity_score) or (None, 0) if no match found
    """
    user_input_lower = user_input.lower().strip()
    best_match = None
    best_score = threshold
    
    for symptom_key, symptom_desc in available_symptoms.items():
        # Check against both the key and description
        key_similarity = SequenceMatcher(None, user_input_lower, symptom_key.lower()).ratio()
        desc_similarity = SequenceMatcher(None, user_input_lower, symptom_desc.lower()).ratio()
        
        max_similarity = max(key_similarity, desc_similarity)
        
        if max_similarity > best_score:
            best_score = max_similarity
            best_match = symptom_key
    
    return best_match, best_score

def get_custom_symptom_input() -> str:
    """
    Get custom symptom input from user.
    
    Returns:
        User's custom symptom text
    """
    print("\n" + "="*60)
    print("CUSTOM SYMPTOM INPUT")
    print("="*60)
    print("Describe your car's symptom in your own words")
    print("(e.g., 'my car makes clicking sounds', 'temperature goes up')\n")
    
    custom_input = input("Enter symptom: ").strip()
    return custom_input

def display_all_symptoms_menu(symptoms_info: Dict[str, str]) -> Tuple[Dict[str, int], Dict[str, int]]:
    """
    Display all 50 symptoms in a menu format and let user select multiple.
    
    Args:
        symptoms_info: Dictionary of available symptoms
        
    Returns:
        Tuple of (final_symptoms_dict, selected_dict)
    """
    selected_symptoms = {}
    symptom_list = list(symptoms_info.items())
    
    print("\n" + "="*60)
    print("AVAILABLE SYMPTOMS - SELECT FROM LIST")
    print("="*60)
    print("\nEnter symptom numbers separated by commas (e.g., 1,5,10)")
    print("Or press Enter to skip and add custom symptoms only\n")
    
    # Display all symptoms
    for idx, (sym_key, sym_desc) in enumerate(symptom_list, 1):
        print(f"{idx:2d}. {sym_desc}")
    
    print("\n" + "="*60)
    
    while True:
        selection = input("Enter symptom numbers (comma-separated) or press Enter to skip: ").strip()
        
        if not selection:
            # User skipped - all symptoms will be 0 initially
            break
        
        try:
            indices = [int(x.strip()) for x in selection.split(',')]
            
            # Validate indices
            valid = True
            for idx in indices:
                if idx < 1 or idx > len(symptom_list):
                    print(f"Invalid number: {idx}. Please enter numbers between 1 and {len(symptom_list)}")
                    valid = False
                    break
            
            if valid:
                # Mark selected symptoms as 1
                for idx in indices:
                    sym_key = symptom_list[idx - 1][0]
                    selected_symptoms[sym_key] = 1
                break
        except ValueError:
            print("Invalid input. Please enter numbers separated by commas (e.g., 1,5,10)")
    
    # Initialize all symptoms to 0, then set selected ones to 1
    final_symptoms = {key: 0 for key in symptoms_info.keys()}
    final_symptoms.update(selected_symptoms)
    
    return final_symptoms, selected_symptoms

def display_custom_symptom_menu(symptoms_info: Dict[str, str]) -> Tuple[Dict[str, int], Dict[str, str]]:
    """
    Display menu for adding custom symptoms not in the predefined list.
    
    Args:
        symptoms_info: Dictionary of available symptoms
        
    Returns:
        Tuple of (symptoms dict, custom_symptoms_matched dict)
    """
    custom_symptoms_matched = {}
    symptoms = {}
    
    print("\n" + "="*60)
    print("ADD CUSTOM SYMPTOMS")
    print("="*60)
    print("Add symptoms not in the predefined list.")
    print("System will match them to the closest predefined symptom.\n")
    
    while True:
        custom_symptom = input("Enter custom symptom (or type 'done' to finish): ").strip()
        
        if custom_symptom.lower() == 'done':
            break
        
        if not custom_symptom:
            print("Symptom cannot be empty. Please try again.")
            continue
        
        # Find the most similar predefined symptom
        best_match, similarity = find_similar_symptom(custom_symptom, symptoms_info, threshold=0.3)
        
        if best_match and similarity > 0.5:
            print(f"\n[OK] Matched to: '{symptoms_info[best_match]}'")
            print(f"    Confidence: {similarity*100:.1f}%\n")
            
            while True:
                confirm = input("Is this correct? (y/n): ").strip().lower()
                if confirm in ['y', 'n']:
                    break
                print("Please enter 'y' or 'n'")
            
            if confirm == 'y':
                if best_match not in custom_symptoms_matched:
                    symptoms[best_match] = 1
                    custom_symptoms_matched[best_match] = custom_symptom
                    print(f"[OK] Added: '{custom_symptom}' -> '{symptoms_info[best_match]}'\n")
            else:
                print("\nClosest matches:\n")
                # Show top 5 similar symptoms
                all_matches = []
                for sym_key, sym_desc in symptoms_info.items():
                    score = SequenceMatcher(None, custom_symptom.lower(), sym_desc.lower()).ratio()
                    all_matches.append((sym_key, sym_desc, score))
                
                all_matches.sort(key=lambda x: x[2], reverse=True)
                
                for i, (key, desc, score) in enumerate(all_matches[:5], 1):
                    print(f"  {i}. {desc} ({score*100:.1f}%)")
                
                selection = input("\nSelect from list (1-5) or press Enter to skip: ").strip().lower()
                if selection in ['1', '2', '3', '4', '5']:
                    selected_idx = int(selection) - 1
                    selected_key = all_matches[selected_idx][0]
                    symptoms[selected_key] = 1
                    custom_symptoms_matched[selected_key] = custom_symptom
                    print(f"[OK] Added: '{custom_symptom}' -> '{symptoms_info[selected_key]}'\n")
                else:
                    print("Skipped.\n")
        else:
            print("\n[INFO] No close matches found.")
            print("Closest symptoms:\n")
            
            # Show top 5 similar symptoms
            all_matches = []
            for sym_key, sym_desc in symptoms_info.items():
                score = SequenceMatcher(None, custom_symptom.lower(), sym_desc.lower()).ratio()
                all_matches.append((sym_key, sym_desc, score))
            
            all_matches.sort(key=lambda x: x[2], reverse=True)
            
            for i, (key, desc, score) in enumerate(all_matches[:5], 1):
                print(f"  {i}. {desc} ({score*100:.1f}%)")
            
            selection = input("\nSelect from list (1-5) or press Enter to skip: ").strip().lower()
            if selection in ['1', '2', '3', '4', '5']:
                selected_idx = int(selection) - 1
                selected_key = all_matches[selected_idx][0]
                symptoms[selected_key] = 1
                custom_symptoms_matched[selected_key] = custom_symptom
                print(f"[OK] Added: '{custom_symptom}' -> '{symptoms_info[selected_key]}'\n")
            else:
                print("Skipped.\n")
    
    return symptoms, custom_symptoms_matched

def get_user_symptoms() -> Dict[str, int]:
    """
    Get symptoms from user with new interactive menu system.
    Users can select from 50 predefined symptoms and/or add custom ones.
    
    Returns:
        Dictionary of symptoms with 0 or 1 values
    """
    from src.core.predict import FaultDiagnosticSystem
    
    symptoms_info = FaultDiagnosticSystem.get_symptom_list()
    all_symptoms = {key: 0 for key in symptoms_info.keys()}
    
    # Step 1: Display all symptoms and let user select
    selected_from_menu, menu_selected = display_all_symptoms_menu(symptoms_info)
    all_symptoms.update(selected_from_menu)
    
    # Display selected symptoms summary
    if menu_selected:
        print("\n" + "="*60)
        print("SELECTED FROM PREDEFINED LIST:")
        print("="*60)
        for sym_key in menu_selected.keys():
            print(f"  [OK] {symptoms_info[sym_key]}")
        print("="*60)
    
    # Step 2: Ask if user wants to add custom symptoms
    print("\n" + "="*60)
    while True:
        add_custom = input("Do you want to add custom symptoms? (y/n): ").strip().lower()
        if add_custom in ['y', 'n']:
            break
        print("Please enter 'y' or 'n'")
    
    custom_symptoms_matched = {}
    if add_custom == 'y':
        custom_symptoms_dict, custom_symptoms_matched = display_custom_symptom_menu(symptoms_info)
        all_symptoms.update(custom_symptoms_dict)
    
    # Step 3: Display final summary
    if menu_selected or custom_symptoms_matched:
        print("\n" + "="*60)
        print("FINAL SYMPTOMS SUMMARY")
        print("="*60)
        
        if menu_selected:
            print("\nFrom Predefined List:")
            for sym_key in menu_selected.keys():
                print(f"  * {symptoms_info[sym_key]}")
        
        if custom_symptoms_matched:
            print("\nCustom Symptoms Added:")
            for matched_key, custom_input in custom_symptoms_matched.items():
                print(f"  * {custom_input}")
                print(f"    -> Matched to: {symptoms_info[matched_key]}")
        
        print("="*60 + "\n")
    else:
        print("\n[WARNING] No symptoms selected!")
        print("="*60 + "\n")
    
    return all_symptoms

def validate_model_path(model_path: str) -> bool:
    """
    Validate that a model file exists.
    
    Args:
        model_path: Path to model file
        
    Returns:
        True if model exists, False otherwise
    """
    return os.path.exists(model_path)

def get_available_models() -> List[str]:
    """
    Get list of available trained models.
    
    Returns:
        List of model paths
    """
    models_dir = 'models'
    available_models = []
    
    if os.path.exists(models_dir):
        for file in os.listdir(models_dir):
            if file.endswith('_model.pkl'):
                available_models.append(os.path.join(models_dir, file))
    
    return available_models

def format_probability(prob: float) -> str:
    """
    Format probability as percentage.
    
    Args:
        prob: Probability value (0-1)
        
    Returns:
        Formatted percentage string
    """
    return f"{prob * 100:.1f}%"

def display_menu() -> str:
    """
    Display main menu and get user choice.
    
    Returns:
        User's menu choice
    """
    print("\n" + "="*60)
    print("CAR FAULT DIAGNOSIS SYSTEM - MAIN MENU")
    print("="*60)
    print("1. Diagnose vehicle fault")
    print("2. Train new models")
    print("3. View available symptoms")
    print("4. Exit")
    print("="*60)
    
    choice = input("Select an option (1-4): ").strip()
    return choice

def display_symptoms_list() -> None:
    """Display list of available symptoms with categories."""
    from src.core.predict import FaultDiagnosticSystem
    
    symptoms_info = FaultDiagnosticSystem.get_symptom_list()
    
    print("\n" + "="*60)
    print("AVAILABLE SYMPTOMS (50 Total)")
    print("="*60)
    
    # Group symptoms by category
    categories = {
        'Engine': range(1, 11),
        'Brake': range(11, 19),
        'Transmission': range(19, 26),
        'Fuel System': range(26, 31),
        'Electrical': range(31, 38),
        'Cooling': range(38, 42),
        'Suspension/Steering': range(42, 48),
        'Other': range(48, 51)
    }
    
    symptom_list = list(symptoms_info.items())
    idx = 1
    
    for category, range_obj in categories.items():
        if idx <= len(symptom_list):
            print(f"\n{category}:")
            for i in range_obj:
                if i <= len(symptom_list):
                    symptom_key, symptom_desc = symptom_list[i-1]
                    print(f"  {i:2d}. {symptom_desc}")
                    idx += 1
    
    print("\n" + "="*60 + "\n")

def confirm_action(prompt: str) -> bool:
    """
    Get user confirmation for an action.
    
    Args:
        prompt: Confirmation prompt
        
    Returns:
        True if user confirms, False otherwise
    """
    while True:
        response = input(f"{prompt} (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")
