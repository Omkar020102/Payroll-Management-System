# from flask import Flask,render_template,request,redirect,session
# from database import get_connection
# from werkzeug.security import generate_password_hash,check_password_hash


# app = Flask(__name__)

# app.secret_key="payroll_secret"


# # -----------------
# # REGISTER
# # -----------------

# @app.route("/register",methods=["GET","POST"])
# def register():

#     if request.method=="POST":

#         username=request.form["username"]
#         password=request.form["password"]
#         role=request.form["role"]


#         password=generate_password_hash(password)


#         db=get_connection()
#         cursor=db.cursor()


#         cursor.execute(
#         """
#         INSERT INTO users(username,password,role)
#         VALUES(%s,%s,%s)
#         """,
#         (username,password,role)
#         )


#         db.commit()

#         cursor.close()
#         db.close()


#         return redirect("/")


#     return render_template("register.html")



# # -----------------
# # LOGIN
# # -----------------

# # @app.route("/",methods=["GET","POST"])
# # def login():


# #     if request.method=="POST":


# #         username=request.form["username"]
# #         password=request.form["password"]


# #         db=get_connection()
# #         cursor=db.cursor()


# #         cursor.execute(
# #         "SELECT * FROM users WHERE username=%s",
# #         (username,)
# #         )


# #         user=cursor.fetchone()
# #         print(user)
# #         print(username)
# #         print(password)

        


# #         if user and check_password_hash(user[2],password):

# #             session["user"]=user[1]
# #             session["role"]=user[3]


# #             return redirect("/dashboard")


# #         else:

# #             return "Invalid Login"

    
# #     return render_template("login.html")


# @app.route("/",methods=["GET","POST"])
# def login():

#     if request.method=="POST":

#         username=request.form["username"]
#         password=request.form["password"]


#         db=get_connection()
#         cursor=db.cursor()


#         cursor.execute(
#             "SELECT * FROM users WHERE username=%s",
#             (username,)
#         )


#         user=cursor.fetchone()


#         print("DATABASE USER:", user)
#         print("PASSWORD ENTERED:", password)


#         if user:

#             if check_password_hash(user[2], password):

#                 session["user"]=user[1]
#                 session["role"]=user[3]

#                 return redirect("/dashboard")

#         return "Invalid Login"


#     return render_template("login.html")
# # -----------------
# # DASHBOARD
# # -----------------

# @app.route("/dashboard")
# def dashboard():

#     if "user" not in session:
#         return redirect("/")


#     db=get_connection()
#     cursor=db.cursor()


#     cursor.execute(
#     "SELECT COUNT(*) FROM salary" 
#     )

#     total_employee=cursor.fetchone()[0]


#     cursor.execute(
#     "SELECT SUM(net_salary) FROM salary"
#     )

#     total_salary=cursor.fetchone()[0]


#     return render_template(
#         "dashboard.html",
#         employee=total_employee,
#         salary=total_salary
#     )



# # -----------------
# # LOGOUT
# # -----------------

# @app.route("/logout")
# def logout():

#     session.clear()

#     return redirect("/")



# if __name__=="__main__":

#     app.run(debug=True)



from flask import Flask, render_template, request, redirect, session
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

app.secret_key = "payroll_secret"


# -------------------------
# REGISTER
# -------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")
        role = request.form.get("role")


        hashed_password = generate_password_hash(password)


        db = get_connection()
        cursor = db.cursor()


        cursor.execute(
            """
            INSERT INTO users(username,password,role)
            VALUES(%s,%s,%s)
            """,
            (username, hashed_password, role)
        )


        db.commit()

        cursor.close()
        db.close()


        return redirect("/")


    return render_template("register.html")



# -------------------------
# LOGIN
# -------------------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")


        db = get_connection()
        cursor = db.cursor()


        cursor.execute(
            "SELECT * FROM users WHERE username=%s",
            (username,)
        )


        user = cursor.fetchone()


        print("USER FROM DATABASE :", user)


        if user:

            if check_password_hash(user[2], password):

                session["username"] = user[1]
                session["role"] = user[3]


                return redirect("/dashboard")


        return "Invalid Username or Password"



    return render_template("login.html")



# -------------------------
# DASHBOARD
# -------------------------

@app.route("/dashboard")
def dashboard():

    if "username" not in session:

        return redirect("/")


    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"]
    )


# -------------------------
# SALARY CALCULATOR
# -------------------------

# -------------------------
# SALARY CALCULATOR
# -------------------------

@app.route("/salary", methods=["GET", "POST"])
def salary():

    if "username" not in session:
        return redirect("/")

    # Fetch salary assigned by Admin
    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT gross_salary,
               total_deductions,
               working_days
        FROM employee_salary
        WHERE username=%s
    """, (session["username"],))

    salary = cursor.fetchone()

    if salary is None:
        cursor.close()
        db.close()
        return "Salary not assigned by Admin."

    gross_salary = float(salary[0])
    total_deductions = float(salary[1])
    working_days = int(salary[2])

    if request.method == "POST":

        # Employee only enters LOP days
        lop_days = float(request.form["lop_days"])

        # Calculate LOP Amount
        lop_amount = (gross_salary / working_days) * lop_days

        # Calculate Net Salary
        net_salary = gross_salary - total_deductions - lop_amount

        # Save Salary History
        cursor.execute("""
            INSERT INTO salary_history
            (
                username,
                gross_salary,
                total_deductions,
                working_days,
                lop_days,
                lop_amount,
                net_salary
            )
            VALUES(%s,%s,%s,%s,%s,%s,%s)
        """, (
            session["username"],
            gross_salary,
            total_deductions,
            working_days,
            lop_days,
            lop_amount,
            net_salary
        ))

        db.commit()

        cursor.close()
        db.close()

        return render_template(
            "salary.html",
            gross_salary=gross_salary,
            total_deductions=total_deductions,
            working_days=working_days,
            lop_days=lop_days,
            lop_amount=round(lop_amount, 2),
            net_salary=round(net_salary, 2)
        )

    cursor.close()
    db.close()

    return render_template(
        "salary.html",
        gross_salary=gross_salary,
        total_deductions=total_deductions,
        working_days=working_days
    )

# -------------------------
# ADMIN - MANAGE SALARY
# -------------------------

@app.route("/admin/salary", methods=["GET", "POST"])
def admin_salary():

    if "username" not in session:
        return redirect("/")

    if session["role"] != "Admin":
        return "Access Denied"

    db = get_connection()
    cursor = db.cursor()

    # Employee list
    cursor.execute("SELECT username FROM users WHERE role='Employee'")
    employees = cursor.fetchall()

    selected_user = request.args.get("username")

    gross_salary = ""
    total_deductions = ""
    working_days = ""

    # Fetch existing salary
    if selected_user:

        cursor.execute("""
        SELECT gross_salary,total_deductions,working_days
        FROM employee_salary
        WHERE username=%s
        """,(selected_user,))

        salary = cursor.fetchone()

        if salary:
            gross_salary = salary[0]
            total_deductions = salary[1]
            working_days = salary[2]

    if request.method=="POST":

        username=request.form["username"]
        gross_salary=request.form["gross_salary"]
        total_deductions=request.form["total_deductions"]
        working_days=request.form["working_days"]

        cursor.execute("""
        INSERT INTO employee_salary
        (username,gross_salary,total_deductions,working_days)

        VALUES(%s,%s,%s,%s)

        ON DUPLICATE KEY UPDATE

        gross_salary=%s,
        total_deductions=%s,
        working_days=%s
        """,
        (
        username,
        gross_salary,
        total_deductions,
        working_days,
        gross_salary,
        total_deductions,
        working_days
        ))

        db.commit()

        return redirect("/admin/salary?username="+username)

    cursor.close()
    db.close()

    return render_template(
        "admin_salary.html",
        employees=employees,
        selected_user=selected_user,
        gross_salary=gross_salary,
        total_deductions=total_deductions,
        working_days=working_days
    )

@app.route("/admin/add_employee", methods=["GET", "POST"])
def add_employee():

    if "username" not in session:
        return redirect("/")

    if session["role"] != "Admin":
        return "Access Denied"

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        db = get_connection()
        cursor = db.cursor()

        # Check if employee already exists
        cursor.execute(
            "SELECT * FROM users WHERE username=%s",
            (username,)
        )

        user = cursor.fetchone()

        if user:
            cursor.close()
            db.close()
            return "Employee already exists."

        cursor.execute("""
            INSERT INTO users(username,password,role)
            VALUES(%s,%s,%s)
        """,
        (
            username,
            hashed_password,
            "User"
        ))

        db.commit()

        cursor.close()
        db.close()

        return redirect("/admin/add_employee")

    return render_template("add_employee.html")

# -------------------------
# LOGOUT
# -------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")



# -------------------------
# RUN SERVER
# -------------------------

if __name__ == "__main__":

    app.run(debug=True)
