from django.shortcuts import render,HttpResponse,redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from tensorflow.keras.models import load_model
import joblib
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')



def HomePage(request):
    return render (request,'home.html')

def SignupPage(request):
    if request.method=='POST':
        uname=request.POST.get('username')
        email=request.POST.get('email')
        pass1=request.POST.get('password1')
        pass2=request.POST.get('password2')

        if pass1!=pass2:
            return HttpResponse("Your password and confrom password are not Same!!")
        else:

            my_user=User.objects.create_user(uname,email,pass1)
            my_user.save()
            return redirect('login')
        



    return render (request,'signup.html')

def LoginPage(request):
    if request.method=='POST':
        username=request.POST.get('username')
        pass1=request.POST.get('pass')
        user=authenticate(request,username=username,password=pass1)
        if user is not None:
            login(request,user)
            return redirect('index')
        else:
            return HttpResponse ("Username or Password is incorrect!!!")

    return render (request,'login.html')

def LogoutPage(request):
    logout(request)
    return redirect('home')

@login_required(login_url='login')
def index(request):
    return render(request, 'index.html')



def getPredictions(type_val, air_temp, proc_temp, rot_speed, torque, tool_wear):
    model = load_model("Models/best_ann_model.h5")
    label_encoder = joblib.load('Models/label_encoder.pkl')
    preprocessor = joblib.load('Models/preprocessor.pkl')
    new_data = {
        'Type': type_val,
        'Air temperature [K]': air_temp,
        'Process temperature [K]': proc_temp,
        'Rotational speed [rpm]': rot_speed,
        'Torque [Nm]': torque,
        'Tool wear [min]': tool_wear
    }
    
    new_df = pd.DataFrame([new_data])
    new_df_processed = preprocessor.transform(new_df)
    prediction_probs = model.predict(new_df_processed)
    predicted_class = np.argmax(prediction_probs, axis=1)[0]

    # Map prediction back to original label
    predicted_label = label_encoder.inverse_transform([predicted_class])[0]
    return predicted_label

def result(request):
    type_val = str(request.GET['Type'])
    air_temp = float(request.GET['Air_temperature'])
    proc_temp = float(request.GET['Process_temperature'])
    rot_speed = int(request.GET['Rotational_speed'])
    torque = float(request.GET['Torque'])
    tool_wear = int(request.GET['Tool_wear'])

    prediction = getPredictions(type_val, air_temp, proc_temp, rot_speed, torque, tool_wear)

    return render(request, 'result.html', {'prediction': prediction})

