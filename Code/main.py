import io
import numpy as np
from fastapi import FastAPI,File,UploadFile ## As here we want to do object detection so we have to upload the image, we can upload video also but there we have to catch frame by frame
from fastapi.responses import StreamingResponse  ## It will basically give to output of ur API result
import torch  ## We will load our model using this torch
from torchvision import models,transforms
from PIL import Image,ImageDraw


model = models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
model.eval()

device =torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

transform = transforms.Compose([
    transforms.ToTensor(),
])


app = FastAPI()

def predict_and_draw(image : Image.Image):

    img_tensor = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        predictions = model(img_tensor)

    prediction = predictions[0]
    boxes = prediction['boxes'].cpu().numpy()
    labels = prediction['labels'].cpu().numpy()
    scores = prediction['scores'].cpu().numpy()

    img_rgb = image.convert("RGB")

    draw = ImageDraw.Draw(img_rgb)

    for box,score in zip(boxes,scores):
        if score>0.7:
            x_min,y_min,x_max,y_max = box
            draw.rectangle([x_min,y_min,x_max,y_max] , outline="red" , width=2)
    
    return img_rgb


@app.get("/")
def read_root():
    return {"message" : "Welcome to the Guns Object Detection API"}


@app.post("/predict/")
async def predict(file:UploadFile=File(...)):

    image_data = await file.read()
    image = Image.open(io.BytesIO(image_data)) ## Converting the image into a Byte array

    output_image = predict_and_draw(image)

    img_byte_arr = io.BytesIO() ## We initialized one empty bytes array
    output_image.save(img_byte_arr , format='PNG') ## Then we saved our image into that empty bytes array in the png format
    img_byte_arr.seek(0)

    return StreamingResponse(img_byte_arr , media_type="image/png")

## Here u have not loaded the model using FasterRCNN path, why ??
## Bcoz in model training basically u saved ur model into ur cpu already during ur model_training.py, so there is no need to fetch that model from this path. It is already there in ur CPU memory, u can also fetch from the path also.
## Running this API: Go to the terminal then go to the command prompt u will use ur uvicorn ---> uvicorn main:app --reload  ---> Then press enter
## Above "main" is the file name, and "app" is the API name which we have specified above in the variable FastAPI
## The uvicorn app will be running on this 8000 port(in localhost), click on the link u will be re-directed to ur 8000 ---> It will be showing us a message "Welcome to the Guns Object Detection API"
## How we can check this API, we can check by two methods: First of all is in-built in the uvicorn, 2nd one is using a third party app---> That app is very famous for API management.
## U will write "/docs" in front to 8000 in the url to get to the swagger ui, there we have a Post request API where there is a route i.e. /predict, and then click on "Try it out" and it will ask u to upload a file, upload any file and then click on "Execute".
## It might fail to detect and the reason for that is that we have trained for only one epoch or bcoz we are training on the CPU machine by executing this code on our local machine(and not on GPU machine)
## Model accuracy might be bad bcoz we have trained for only one epoch but if we train for 10 to 20 epochs then definitely the model accuracy will increase.
## Accuracy is bad bcoz we are training on CPU ---> That can also be one case
## If u are training two models, one is on GPU and the other one is on CPU, the GPU will have a greater accuracy than the CPU one although they are trained for same epochs.
## The predictions here might be bad bcoz we have trained for only one epoch.
## This is the first method for trying out ur API's

## 2nd Method
## Go to ur browser and write "postman download", download this postman from here(for windows), after downloading make one account using anything google, facebook, and anything, better go with the google option.
## After that open ur postman, on the top nav bar beside overview we have a "+" button, click on it, then it will ask u what is the request type we have many options like GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS, so here we select Post, make ensure that ur app is running(using the uvicorn command used above) bcoz if not it will not be able to predict using Postman also.
## Then we will enter the url i.e. on which url ur API is running our url here is localhost:8000, copy the url and paste it there.
## Give the proper url ---> http://127.0.0.1:8000/predict/  ---> Bcoz our endpoint here is : /predict/
## After pasting the url go to the body(this is present below of where u entered the url), then there go to the form data
## Here there are two options key and value, what our key will be our key will be this ---> file(which we have in the above predict function/predict route), in key u will write: file, now in the options instead of text select File.
## Now in value we can select the files click on "+ New file from local machine", click on it and select any picture.
## Then on the top click on "Send", and it will give u result in a bit.
## Here u can also give multiple files and check, like giving two files, three files and then check accordingly.
## U can add the file the same way u added above.

## U can also do the CI-CD deployment, everything remains same just few modifications ----> First of all the docker file will change in the docker file first thing that will change is the dependency segment.
## Instead of tensorflow dependency that we used in Anime Recommender System u will use Pytorch dependencies, u can generate that dockerfile using chatgpt.
## Rest of the things will remain same only just change the dockerfile a bit.

