
from app.core.database import SessionLocal
from app.models.skill import Skill
from app.models.assessment import Assessment, AssessmentQuestion


ASSESSMENTS = [
    {
        "title": "Java Fundamentals Assessment",
        "skill": "Java",
        "category": "Programming",
        "difficulty": "beginner",
        "description": "Test your understanding of Java syntax, variables, OOP, and exceptions.",
        "questions": [
            ("Which keyword declares a class in Java?", "class", "define", "struct", "object", "A", "The class keyword declares a Java class."),
            ("Which method is the usual Java program entry point?", "start()", "main()", "run()", "init()", "B", "Java applications commonly start at public static void main(String[] args)."),
            ("Which type stores true or false?", "int", "char", "boolean", "String", "C", "The boolean type stores true or false."),
            ("Which operator checks equality for primitive values?", "=", "==", "!=", "equals=", "B", "The == operator compares primitive values."),
            ("Which keyword creates an object?", "new", "this", "make", "create", "A", "The new keyword creates an object."),
            ("Which collection stores unique elements?", "ArrayList", "HashSet", "ArrayList only", "StringBuilder", "B", "HashSet stores unique elements."),
            ("Which block handles an exception?", "try-catch", "if-else", "for-while", "switch-case", "A", "try-catch handles exceptions."),
            ("Which keyword inherits a class?", "implements", "inherits", "extends", "superclass", "C", "A class uses extends to inherit another class."),
            ("Which type is used for a single character?", "String", "char", "boolean", "byte[]", "B", "char represents a single UTF-16 code unit."),
            ("Which access modifier allows access only within the declaring class?", "public", "protected", "default", "private", "D", "private restricts access to the declaring class."),
        ],
    },
    {
        "title": "C++ Fundamentals Assessment",
        "skill": "C++",
        "category": "Programming",
        "difficulty": "beginner",
        "description": "Test C++ syntax, data types, functions, pointers, and classes.",
        "questions": [
            ("Which header provides std::cout?", "iostream", "string", "fstream", "vector", "A", "iostream provides standard input and output streams."),
            ("Which operator accesses a member through an object pointer?", ".", "::", "->", "&", "C", "The arrow operator accesses members through a pointer."),
            ("Which symbol ends a typical C++ statement?", ":", ";", ",", ".", "B", "Most C++ statements end with a semicolon."),
            ("Which keyword creates a class?", "structonly", "object", "class", "define", "C", "The class keyword declares a class."),
            ("Which container is a dynamic array?", "vector", "pair", "stackframe", "tupleonly", "A", "std::vector is a resizable sequence container."),
            ("Which operator obtains an object's address?", "*", "&", "->", "%", "B", "The unary & operator obtains an object's address."),
            ("Which function is called automatically when an object is destroyed?", "constructor", "main", "destructor", "friend", "C", "A destructor runs when an object's lifetime ends."),
            ("Which keyword declares a constant variable?", "constant", "final", "staticonly", "const", "D", "const prevents modification through that variable."),
            ("Which loop checks its condition before each iteration?", "while", "do-while only after body", "none", "goto", "A", "A while loop checks the condition before its body."),
            ("Which feature lets functions share a name with different parameter lists?", "inheritance", "overloading", "encapsulation", "casting", "B", "Function overloading uses different parameter lists."),
        ],
    },
    {
        "title": "Data Structures & Algorithms Assessment",
        "skill": "Data Structures and Algorithms",
        "category": "Computer Science",
        "difficulty": "intermediate",
        "description": "Evaluate searching, sorting, stacks, queues, trees, and complexity.",
        "questions": [
            ("What is the time complexity of binary search on a sorted array?", "O(n)", "O(log n)", "O(n log n)", "O(1) always", "B", "Binary search halves the search interval each step."),
            ("Which data structure follows LIFO?", "Queue", "Tree", "Stack", "Graph", "C", "A stack uses last-in, first-out ordering."),
            ("Which data structure follows FIFO?", "Stack", "Queue", "Heap", "Set", "B", "A queue uses first-in, first-out ordering."),
            ("What is the worst-case time complexity of linear search?", "O(1)", "O(log n)", "O(n)", "O(n log n)", "C", "Linear search may inspect every element."),
            ("Which traversal visits left subtree, root, then right subtree?", "Preorder", "Inorder", "Postorder", "Level order", "B", "Inorder traversal follows left-root-right."),
            ("Which structure is commonly used for BFS?", "Stack", "Queue", "Hash only", "Recursion only", "B", "Breadth-first search processes a queue of vertices."),
            ("What is the average lookup time of a well-designed hash table?", "O(1)", "O(log n)", "O(n log n)", "O(n²)", "A", "Hash tables offer average constant-time lookup under suitable assumptions."),
            ("Which sorting algorithm is stable in its standard implementation?", "Selection sort", "Heap sort", "Merge sort", "Quick sort", "C", "Merge sort can preserve the relative order of equal elements."),
            ("What is the time complexity of accessing an array element by index?", "O(n)", "O(log n)", "O(1)", "O(n²)", "C", "Arrays support constant-time indexed access."),
            ("Which structure is best suited to model hierarchical relationships?", "Queue", "Tree", "Stack", "Hash function", "B", "Trees represent parent-child hierarchies."),
        ],
    },
    {
        "title": "DBMS Fundamentals Assessment",
        "skill": "DBMS",
        "category": "Databases",
        "difficulty": "intermediate",
        "description": "Test relational databases, keys, normalization, transactions, and SQL concepts.",
        "questions": [
            ("What uniquely identifies a row in a table?", "Foreign key", "Primary key", "View", "Index only", "B", "A primary key uniquely identifies each row."),
            ("What does a foreign key do?", "Sorts rows", "Encrypts a table", "References a key in another or the same table", "Deletes duplicates automatically", "C", "A foreign key enforces a relationship between records."),
            ("What does ACID stand for in transactions?", "Atomicity, Consistency, Isolation, Durability", "Accuracy, Control, Indexing, Data", "Access, Commit, Insert, Delete", "None of these", "A", "ACID describes core transaction properties."),
            ("Which normal form removes partial dependency on a composite key?", "1NF", "2NF", "3NF", "4NF", "B", "Second normal form addresses partial functional dependencies."),
            ("Which SQL command retrieves data?", "GET", "OPEN", "SELECT", "FETCHTABLE", "C", "SELECT retrieves rows from database tables or views."),
            ("What is a database index primarily used for?", "Speeding up data retrieval", "Replacing backups", "Guaranteeing no errors", "Storing passwords in plain text", "A", "Indexes can improve lookup performance."),
            ("Which operation combines related rows from tables?", "JOIN", "DROP", "TRUNCATE", "RENAME", "A", "JOIN combines rows using a matching condition or join rule."),
            ("What does COMMIT do?", "Undoes a transaction", "Saves transaction changes", "Deletes a database", "Creates a view", "B", "COMMIT makes the transaction's changes permanent."),
            ("Which command removes a table definition?", "DELETE", "UPDATE", "DROP", "SELECT", "C", "DROP TABLE removes the table definition and its data."),
            ("What is a candidate key?", "Any non-unique column", "A minimal set of attributes that uniquely identifies a row", "A backup copy", "A type of join", "B", "A candidate key is a minimal superkey."),
        ],
    },
    {
        "title": "Object-Oriented Programming Assessment",
        "skill": "Object-Oriented Programming",
        "category": "Computer Science",
        "difficulty": "intermediate",
        "description": "Assess encapsulation, inheritance, polymorphism, abstraction, and objects.",
        "questions": [
            ("Which principle bundles data and methods and controls access to them?", "Inheritance", "Encapsulation", "Compilation", "Iteration", "B", "Encapsulation groups state and behavior behind a controlled interface."),
            ("Which concept allows a class to derive behavior from another class?", "Inheritance", "Casting", "Recursion", "Overloading only", "A", "Inheritance allows a derived class to reuse or extend a base class."),
            ("Which concept allows one interface to have multiple implementations?", "Polymorphism", "Serialization", "Indexing", "Normalization", "A", "Polymorphism lets the same interface produce different behavior."),
            ("What is an object?", "A database query", "An instance of a class", "A loop", "A compiler", "B", "An object is an instance of a class."),
            ("What is abstraction?", "Exposing every implementation detail", "Hiding essential behavior", "Showing essential features while hiding implementation details", "Duplicating code", "C", "Abstraction focuses on relevant behavior and hides implementation details."),
            ("Which method commonly initializes a new object?", "Destructor", "Constructor", "Operator only", "Namespace", "B", "A constructor initializes an object's state."),
            ("What is method overriding?", "Defining the same method name with different parameters only", "Redefining an inherited method in a subclass", "Deleting a method", "Making every method private", "B", "Overriding supplies a subclass implementation of an inherited method."),
            ("Which relationship represents a strong whole-part ownership in common OOP terminology?", "Inheritance", "Composition", "Overloading", "Casting", "B", "Composition models ownership of component objects by a containing object."),
            ("Why use an interface or abstract type?", "To enforce a common contract", "To prevent all reuse", "To remove all methods", "To store only numbers", "A", "Interfaces and abstract types define contracts for implementations."),
            ("Which access level generally provides the widest visibility?", "private", "protected", "public", "local", "C", "Public members are accessible wherever the language's access rules permit."),
        ],
    },
    {
        "title": "HTML & CSS Fundamentals Assessment",
        "skill": "HTML and CSS",
        "category": "Web Development",
        "difficulty": "beginner",
        "description": "Test semantic HTML, selectors, layout, and responsive design basics.",
        "questions": [
            ("What is HTML primarily used for?", "Structuring web content", "Querying databases", "Managing operating-system processes", "Training models", "A", "HTML defines the structure and meaning of web content."),
            ("Which HTML element creates a hyperlink?", "<link>", "<a>", "<href>", "<url>", "B", "The anchor element creates hyperlinks."),
            ("Which element represents the main content of a page?", "<bodytext>", "<sectiononly>", "<main>", "<contentroot>", "C", "The main element represents the dominant page content."),
            ("What does CSS control?", "Page presentation and layout", "Server authentication only", "Database schemas", "Network routing", "A", "CSS styles the appearance and layout of web documents."),
            ("Which selector targets an element with id=\"hero\"?", ".hero", "#hero", "hero()", "*hero", "B", "The # selector targets an ID."),
            ("Which CSS layout system is designed for one-dimensional layouts?", "Flexbox", "SQL", "DOMParser", "HTTP", "A", "Flexbox is designed primarily for one-dimensional row or column layouts."),
            ("Which property changes text color?", "font-style", "background-image", "color", "text-weight", "C", "The color property sets foreground text color."),
            ("What does a media query help implement?", "Responsive styling based on device or viewport conditions", "Database joins", "Password hashing", "HTML validation only", "A", "Media queries apply styles under specified media conditions."),
            ("Which attribute provides alternative text for an image?", "title only", "src", "alt", "href", "C", "The alt attribute provides a text alternative for an image."),
            ("Which box-model property adds space inside an element's border?", "margin", "padding", "outline", "gap only", "B", "Padding is the space between content and border."),
        ],
    },
    {
        "title": "JavaScript Fundamentals Assessment",
        "skill": "JavaScript",
        "category": "Web Development",
        "difficulty": "beginner",
        "description": "Evaluate JavaScript variables, functions, arrays, promises, and DOM basics.",
        "questions": [
            ("Which keyword declares a block-scoped variable that can be reassigned?", "const", "let", "static", "define", "B", "let declares a block-scoped, reassignment-permitted binding."),
            ("Which operator checks strict equality?", "=", "==", "===", "=>", "C", "Strict equality compares values without type coercion."),
            ("Which method adds an item to the end of an array?", "push()", "pop()", "shift()", "slice()", "A", "push adds one or more elements to the end of an array."),
            ("How is an arrow function commonly written?", "function => x", "() => {}", "class -> {}", "def () {}", "B", "The arrow syntax uses => between parameters and the function body."),
            ("Which value represents intentional absence of a value?", "undefined only", "null", "NaN only", "false only", "B", "null explicitly represents an intentional absence of an object value."),
            ("Which method selects an element by CSS selector?", "getStyle()", "querySelector()", "selectCSS()", "findHTML()", "B", "document.querySelector selects the first matching element."),
            ("What does JSON.parse() do?", "Converts a JSON string into a JavaScript value", "Converts HTML into CSS", "Encrypts a string", "Sends an HTTP request", "A", "JSON.parse parses JSON text into a JavaScript value."),
            ("Which construct handles a rejected Promise using async/await?", "try-catch", "switch only", "for-in", "with", "A", "try-catch can handle exceptions from awaited promises."),
            ("Which array method creates a new array by transforming each item?", "filter()", "map()", "find()", "includes()", "B", "map returns a new array containing transformed values."),
            ("Which keyword prevents reassignment of a binding?", "let", "var", "const", "mut", "C", "const prevents reassignment of the binding."),
        ],
    },
    {
        "title": "Machine Learning Fundamentals Assessment",
        "skill": "Machine Learning",
        "category": "AI and Data Science",
        "difficulty": "intermediate",
        "description": "Test supervised learning, evaluation, overfitting, and model preparation.",
        "questions": [
            ("Which task predicts a continuous numerical value?", "Classification", "Regression", "Clustering", "Association rules", "B", "Regression models continuous target values."),
            ("Which task predicts a discrete category?", "Regression", "Classification", "Dimensionality only", "Normalization", "B", "Classification predicts labels or categories."),
            ("Why split data into training and test sets?", "To evaluate performance on unseen data", "To guarantee perfect accuracy", "To remove every outlier", "To increase the number of features automatically", "A", "A held-out test set estimates performance on unseen examples."),
            ("What is overfitting?", "A model learns training details too closely and generalizes poorly", "A model has no parameters", "A dataset contains no labels", "A model always predicts the mean", "A", "Overfitting occurs when a model fails to generalize from training data."),
            ("Which metric is commonly used for classification?", "Mean squared error only", "Accuracy", "R-squared only", "Inertia only", "B", "Accuracy is one common classification metric, though it is not always sufficient."),
            ("What is a feature?", "An input variable used by a model", "Always the target label", "The final accuracy score", "A model checkpoint only", "A", "Features are input variables used for prediction."),
            ("What is a target in supervised learning?", "An input column only", "The value or label the model learns to predict", "A train-test split", "A hyperparameter search", "B", "The target is the outcome a supervised model predicts."),
            ("Why scale numerical features for some algorithms?", "To put features on comparable scales", "To guarantee no overfitting", "To turn labels into images", "To delete missing values automatically", "A", "Scaling can help distance-based and gradient-based algorithms."),
            ("Which method combines multiple decision trees using random subsets of data and features?", "Random Forest", "Linear Regression", "K-means", "PCA", "A", "Random Forest combines many randomized decision trees."),
            ("What is cross-validation used for?", "Estimating model performance across multiple data splits", "Replacing all test labels", "Guaranteeing causation", "Encrypting training data", "A", "Cross-validation evaluates performance over multiple partitions."),
        ],
    },
]


def get_or_create_skill(db, name, category):
    skill = db.query(Skill).filter(Skill.name.ilike(name)).first()

    if skill:
        if not skill.is_active:
            skill.is_active = True
        return skill

    skill = Skill(
        name=name,
        category=category,
        description=f"Knowledge and practical ability in {name}.",
        is_active=True,
    )
    db.add(skill)
    db.flush()
    return skill


def seed_assessments():
    db = SessionLocal()

    try:
        added = 0
        skipped = 0

        for item in ASSESSMENTS:
            existing = (
                db.query(Assessment)
                .filter(Assessment.title == item["title"])
                .first()
            )

            if existing:
                print(f"SKIPPED (already exists): {item['title']}")
                skipped += 1
                continue

            skill = get_or_create_skill(
                db,
                item["skill"],
                item["category"],
            )

            assessment = Assessment(
                title=item["title"],
                skill_id=skill.id,
                description=item["description"],
                difficulty=item["difficulty"],
                duration_minutes=15,
                is_active=True,
            )
            db.add(assessment)
            db.flush()

            for question, a, b, c, d, correct, explanation in item["questions"]:
                db.add(
                    AssessmentQuestion(
                        assessment_id=assessment.id,
                        question_text=question,
                        option_a=a,
                        option_b=b,
                        option_c=c,
                        option_d=d,
                        correct_option=correct,
                        explanation=explanation,
                    )
                )

            print(f"ADDED: {item['title']} ({len(item['questions'])} questions)")
            added += 1

        db.commit()

        print("\nSeed completed.")
        print(f"Added: {added}")
        print(f"Skipped: {skipped}")

        print("\nCurrent active assessments:")
        assessments = (
            db.query(Assessment)
            .filter(Assessment.is_active.is_(True))
            .order_by(Assessment.id)
            .all()
        )

        for assessment in assessments:
            print(
                f"- {assessment.title}: "
                f"{len(assessment.questions)} questions"
            )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_assessments()