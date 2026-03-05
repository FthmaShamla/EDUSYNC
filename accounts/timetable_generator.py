import random
import copy

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
PERIODS_PER_DAY = 6

# Subject constraints definitions from user requirements
# Format: (Subject Name, Subject Type, Teacher Name, Periods Needed)
# Types: 'general' (2 periods), 'core' (3 periods), 'lab' (3 continuous periods)

ODD_SEMESTER_SUBJECTS = {
    "CPS1": [
        ("Communication Skills in English", "general", "vahhab", 2),
        ("Mathematics I", "core", "harifa", 4),
        ("Applied Physics I", "core", "saida", 3),
        ("Applied Chemistry", "core", "abdul", 3),
        ("Engineering Graphics", "lab", "nasar", 3),
        ("Applied Physics Lab", "lab", "saida", 3),
        ("Applied Chemistry Lab", "lab", "abdul", 3),
        ("Introduction to IT Systems Lab", "lab", "rafi", 3),
        ("Engineering Workshop Practice lab", "lab", "unassigned", 3),
        ("Sports and Yoga", "lab", "mahir", 3)
    ],
    "CPS3": [
        ("Computer Organisation", "core", "rafi", 4),
        ("Programming in C", "core", "ziyad", 4),
        ("Database Management Systems", "core", "raseena", 4),
        ("Digital Computer Fundamentals", "core", "ali", 3),
        ("Programming in C Lab", "lab", "ziyad", 3),
        ("Database Management System Lab", "lab", "raseena", 3),
        ("Digital Computer Fundamentals Lab", "lab", "ali", 3),
        ("Web Technology Lab", "lab", "shibila", 3),
        ("Computer System Hardware Lab", "lab", "ali", 3)
    ],
    "CPS5": [
        ("Project Management and Software Engineering", "core", "raseena", 3),
        ("Embedded System and Real Time Operating System", "core", "rafi", 4),
        ("Operating System", "core", "shibila", 4),
        ("Virtualisation Technology and Cloud Computing", "core", "nasar", 4),
        ("Embedded Systems and Real Time Operating System Lab", "lab", "rafi", 3),
        ("System Administration Lab", "lab", "shibila", 3), 
        ("Virtualisation Technology and Cloud Computing Lab", "lab", "nasar", 3),
        ("Seminar", "lab", "nasar", 3),
        ("Major Project", "lab", "nasar", 3)
    ]
}

EVEN_SEMESTER_SUBJECTS = {
    "CPS2": [
        ("Mathematics II", "core", "harifa", 4),
        ("Applied Physics II", "core", "saida", 4),
        ("Environmental Science", "general", "abdul", 2),
        ("Fundamentals of Electrical & Electronics Engineering", "core", "shareefa", 3),
        ("Problem Solving and Programming", "core", "rafi", 3),
        ("Communication Skills in English Lab", "general", "vahhab", 2),
        ("Applied Physics Lab", "lab", "saida", 3),
        ("Fundamentals of Electrical & Electronics Engineering Lab", "lab", "nasar", 3),
        ("Problem Solving and Programming Lab", "lab", "rafi", 3),
        ("Engineering Workshop Practice lab", "lab", "unassigned", 3)
    ],
    "CPS4": [
        ("Object Oriented Programming", "core", "raseena", 4),
        ("Computer Communication and Networks", "core", "rafi", 4),
        ("Data Structures", "core", "ziyad", 4),
        ("Community Skills in Indian Knowledge System", "core", "shibila", 3),
        ("Object Oriented Programming Lab", "lab", "raseena", 3),
        ("Web Programming Lab", "lab", "shibila", 3),
        ("Data Structures Lab", "lab", "ziyad", 3),
        ("Application Development Lab", "lab", "shibila", 3),
        ("Minor Project", "core", "shibila", 3)
    ],
    "CPS6": [
        ("Entrepreneurship and Startup", "core", "ziyad", 4),
        ("Contemporary Electronics", "core", "anju", 4),
        ("Internet of Things", "core", "raseena", 4),
        ("Indian Constitution", "general", "harifa", 2),
        ("Computer Network Engineering", "core", "ali", 1),
        ("Computer Network Engineering Lab", "lab", "ali", 3),
        ("Smart Device Programming Lab", "lab", "nasar", 3),
        ("Internet of Things Lab", "lab", "raseena", 3),
        ("Major Project", "superlab", "nasar", 6)
    ]
}

class TimetableGenerator:
    def __init__(self, semester_type):
        self.semester_type = semester_type # 'odd' or 'even'
        self.classes = list(ODD_SEMESTER_SUBJECTS.keys()) if semester_type == 'odd' else list(EVEN_SEMESTER_SUBJECTS.keys())
        self.subjects_data = ODD_SEMESTER_SUBJECTS if semester_type == 'odd' else EVEN_SEMESTER_SUBJECTS
        self.timetable = {cls: {day: {period: None for period in range(1, PERIODS_PER_DAY + 1)} for day in DAYS_OF_WEEK} for cls in self.classes}
        
    def generate(self):
        # We need to fill the timetable satisfying constraints
        # 1. No teacher is teaching two classes at the identical day+period
        # 2. Labs must be continuous 3 periods (1-3 or 4-6)
        # 3. Each subject gets exact number of periods.
        
        # A simple randomized heuristic solver (with backoff/retry)
        max_attempts = 100
        
        for attempt in range(max_attempts):
            self._clear_timetable()
            success = self._try_generate_schedule()
            if success:
                self._fill_remaining_with_free()
                return self.timetable
                
        # If unable to find absolutely conflict-free in 100 tries, return best effort or empty
        print(f"Warning: Could not find perfect schedule after {max_attempts} attempts.")
        self._fill_remaining_with_free()
        return self.timetable
        
    def _clear_timetable(self):
        for cls in self.classes:
            for day in DAYS_OF_WEEK:
                for period in range(1, PERIODS_PER_DAY + 1):
                    self.timetable[cls][day][period] = None

    def _fill_remaining_with_free(self):
        # User wants unused periods to remain as plain subjects, without random filler tasks like Mentoring.
        for cls in self.classes:
            for day in DAYS_OF_WEEK:
                for period in range(1, PERIODS_PER_DAY + 1):
                    if not self.timetable[cls][day][period]:
                        self.timetable[cls][day][period] = {"name": "Free", "teacher": "unassigned"}

    def _is_teacher_available(self, day, period, teacher):
        # unassigned teachers are always available
        if teacher == "unassigned":
            return True
        for cls in self.classes:
            slot = self.timetable[cls][day][period]
            if slot and slot['teacher'] == teacher:
                return False
        return True

    def _is_teacher_available_for_block(self, day, start_period, teacher):
        for p in range(start_period, start_period + 3):
            if not self._is_teacher_available(day, p, teacher):
                return False
        return True

    def _try_generate_schedule(self):
        # Prepare list of subjects to schedule
        tasks = []
        for cls in self.classes:
            for subj_tuple in self.subjects_data[cls]:
                name, stype, teacher, needed = subj_tuple
                if stype in ["lab", "superlab"]:
                    blocks_needed = 2 if stype == "superlab" else 1
                    tasks.append({"cls": cls, "name": name, "type": "lab", "teacher": teacher, "blocks": blocks_needed})
                else:
                    # Needs N individual blocks
                    tasks.append({"cls": cls, "name": name, "type": stype, "teacher": teacher, "blocks": needed})
                    
        # Schedule labs first (hardest constraints)
        labs = [t for t in tasks if t["type"] == "lab"]
        theories = [t for t in tasks if t["type"] != "lab"]
        
        # Randomize to prevent getting stuck in same bad pattern
        random.shuffle(labs)
        random.shuffle(theories)
        
        # Place Labs
        for lab in labs:
            if not self._place_lab(lab):
                return False
                
        # Place Theories
        for theory in theories:
            if not self._place_theory(theory):
                return False
                
        return True

    def _place_lab(self, lab):
        cls = lab["cls"]
        teacher = lab["teacher"]
        blocks_needed = lab["blocks"] # 1 for standard lab, 2 for major project
        
        # Gathering all valid 3-period blocks
        valid_blocks = []
        for day in DAYS_OF_WEEK:
            for start_p in [1, 4]:
                if all(self.timetable[cls][day][p] is None for p in range(start_p, start_p + 3)):
                    if self._is_teacher_available_for_block(day, start_p, teacher):
                        valid_blocks.append((day, start_p))
                        
        if len(valid_blocks) < blocks_needed:
            return False
            
        random.shuffle(valid_blocks)
        
        for i in range(blocks_needed):
            day, start_p = valid_blocks[i]
            for p in range(start_p, start_p + 3):
                display_title = f"{lab['name']} ({teacher})" if teacher != "unassigned" else lab['name']
                self.timetable[cls][day][p] = {"name": display_title, "teacher": teacher}
            
        return True
        
    def _place_theory(self, theory):
        cls = theory["cls"]
        teacher = theory["teacher"]
        blocks_needed = theory["blocks"]
        
        # First gather all valid individual slots
        valid_slots = []
        for day in DAYS_OF_WEEK:
            for p in range(1, PERIODS_PER_DAY + 1):
                if self.timetable[cls][day][p] is None and self._is_teacher_available(day, p, teacher):
                    valid_slots.append((day, p))
                    
        if len(valid_slots) < blocks_needed:
            return False # Not enough slots
            
        selected_slots = []
        days_used = set()
        
        # Priority 1: Try to place pairs back-to-back on consecutive periods if we need >= 2 blocks
        # Only do this once per subject to avoid 4 back-to-back periods (e.g. maths taking 4 periods straight)
        if blocks_needed >= 2:
            # Look for consecutive slots in valid_slots
            random.shuffle(valid_slots)
            for day, p in list(valid_slots):
                if (day, p+1) in valid_slots and day not in days_used:
                    # We found a consecutive pair!
                    selected_slots.extend([(day, p), (day, p+1)])
                    days_used.add(day)
                    valid_slots.remove((day, p))
                    valid_slots.remove((day, p+1))
                    blocks_needed -= 2
                    break
        
        # Priority 2: Try to distribute remaining across different days
        for day, p in list(valid_slots):
            if blocks_needed == 0:
                break
            if day not in days_used:
                selected_slots.append((day, p))
                days_used.add(day)
                valid_slots.remove((day, p))
                blocks_needed -= 1
                    
        # Priority 3: Just dump them anywhere if there's no unique days left
        if blocks_needed > 0:
            for day, p in list(valid_slots):
                if blocks_needed == 0:
                    break
                selected_slots.append((day, p))
                blocks_needed -= 1
                        
        if blocks_needed > 0:
            return False
            
        for day, p in selected_slots:
            display_title = f"{theory['name']} ({teacher})" if teacher != "unassigned" else theory['name']
            self.timetable[cls][day][p] = {"name": display_title, "teacher": teacher}
            
        return True
