#!/usr/bin/env python
# coding: utf-8

## We will be executing all of this on Kaggle Notebooks as kaggle provides gpu and all
## Go to ur Kaggle link for "Guns Object Detection" dataset on the top right hand side u have "New Notebook" option click on it
## Rename the notebook to guns object detection ---> We are doing guns object detection using pytorch
## Now there on the top nav bar go to the settings, there u go to "Accelerator" and then we can select this 'GPU P100' ----> It will give u around 16GB of GPU Memory

# In[1]:


import cv2  ## OpenCV --> Library built in python to deal with ur images, video processing and all
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import albumentations as A 
import requests

from io import BytesIO  ## Basically it handles in-memory binary streams bcoz ur images, videos are all binary, so for dealing with those binary numbers and all we want this BytesIO(Bytes Input and Output)

from PIL import Image ## PIL is our pillow library ---> Pillow library deals with image manipulation and image processing, u want to scale down image, scale up image, RGB conversion

import random 
import torch ## Bcoz we are using pytorch

from tqdm.notebook import tqdm   ## Basically when u run something u get a progress bar, this is a jupyter notebook specific library it doesn't work outside the jupyter notebook ----> basially this library is used to generate ur progress bars ----> so when u are doing looping it will show u progress bar. 

import torch.nn as nn   ## For creating neural networks in pytorch ---> nn refers to neural networks

from torch._C import device   ## Basically it is a module for handling ur device. ----> There are two types of device: 1.CPU 2.GPU if i was working on my local pc so my device would be CPU, but since i m working on kaggle notebooks i.e. providing me free GPU so my device would be GPU, so to configure that device we need this library

import torch.optim as optim   ## Then we want to import optimization algorithms like SGD and Adam 

import torch.autograd.grad_mode as grad_mode ## Then we want automatic gradient computation also, for that we imported this

from torch.autograd import Function as F ## Then we want automatic diffrentiation also and custom gradient function also

from torch.utils.data import Dataset , DataLoader  ## These two classes are used to deal with ur datasets to load ur data more efficiently in pytorch efficient/reliable format

import torchvision  ## It is a computer vision package in ur pytorch with some pretrained models it has some pretrained models already inside this for object detection and all our tasks.

from torchvision.models.detection.faster_rcnn import FastRCNNPredictor ## We are using FasterRCNN for our object detection
from torchvision.models.detection import FasterRCNN   ## Function for that model


from torchvision.models.detection import fasterrcnn_resnet50_fpn  ## The network on which this model is trained, we basically want one fpn ---> fpn is feature pyramid network, so we will be using 'resnet50_fpn' for our faster rcnn, on this our faster_rcnn will work


from torchvision.models.detection.rpn import AnchorGenerator  ## Now we want one Anchor Generation


# In[2]:


if torch.cuda.is_available(): ## So this will check whether GPU is available or not
    device = torch.device("cuda")  ## If GPU is available set the device to ur cuda
else:
    device = torch.device("cpu")  ## If not set the device to CPU.


# In[3]:


device  ## When u run this it will show u Cuda ---> Why ?? Basically we have the GPU, but if i just go to settings then go to accelerator and then select None and again re-run the code so now it will show u device as CPU. Again re-set it to GPU after testing as GPU is better
## Each time u change the device it will re-start the jupyter kernel
## It will show starting container why so ?? ---> Bcoz all this is working on ur Linux Machine that are at the backend of ur kaggle notebooks and those are running via dockers/docker containers
## Cuda means ur GPU is being used


# In[7]:

## First function is abt displaying the image with bounding boxes(which we use in object detection)
def imgshow(number , title=None , size=5):  ## First of all u have to select the directory where ur labels and images are stored, we are calling it root directory

    root = "/kaggle/input/guns-object-detection/" ## In ur kaggle notebook on the right hand side under Input we have Datasets there we have a copy button to copy the file path and add it here
    image = cv2.imread(root+"Images/" + str(number) + ".jpeg") ## Reading the image file using opencv, inside root directory we will go inside this images folder, then passing number as our images are defined like that only for eg. 1.jpeg, 100.jpeg etc so this is that number, we are passing the path here.

    file = open(root+"Labels/" + str(number) +".txt" , "r") ## Now we are opening the corresponding label file, in this file u will find 1.txt, this 1.txt corresponds to 1.jpeg, this 1.txt is basically the label of the 1.jpeg image, we have the image and now we are finding the corresponding label to that image, we are opening it in read mode
    txt_data = file.readlines() ## Reading the data from this file and storing it inside the txt variable
    file.close() ## Close the file

    ## Then we are looping into each bounding box in the label file
    for i in range(0,int(txt_data[0])):  ## What is this 0 ?? ---> The txt files in labels consists of number of things the first one is number of object, we are doing guns prediction right so how many guns are in that image like in 122.jpeg image how many guns are there so it is specifying 2, this is at index 0 then at index 1 the first line is giving the bounding box of the first gun and this second line(index 2) is giving bounding box of the 2nd gun
        indices = [int(x) for x in txt_data[i+1].split()] ## Get the coordinate of bounding box and store it inside indices ---> basically we are storing coordinates
        start_point = (indices[0] , indices[1]) ## (x1, y1) coordinate
        end_point = (indices[2] , indices[3])   ## (x2,y2) coordinate

        cv2.rectangle(image , start_point , end_point , (0,0,255) , 2) ## Now we are drawing the rectangle, passing color by : (0,0,255) ---> As it is in (B,G,R) format, so we pass (0,0,255) for red color, '2' means the thickness of ur bounding box

    aspect_ratio = image.shape[0] / image.shape[1]  ## Here we are basically adjusting the aspect ratio ---> What is it ?? It is height and width of the image, so that we can adjust its display size. At the 0th index of the image we have got the height and at the 1th index we have got the width. What is Aspect Ratio ?? ---> Height/Width is known as aspect ratio.

    plt.figure(figsize=(size+aspect_ratio,size)) ## U want to display that rectangle on image as similiar size as of the original image, that's why we calculated the aspect ratio of the original image and the image that we are showing we are configuring it according to the ratio of our original image ---> So original image and processed image looks same

    plt.imshow(cv2.cvtColor(image,cv2.COLOR_BGR2RGB))  ## Showing the image, plt.imshow can only show the images that are in RGB format and when u are reading the images from cv2 basically ur image is readed in the format of BGR but plt.imshow can't work with BGR u have to give it RGB. So we are converting i.e cvtColor we are applying cvtColor on our image and converting it from BGR to RGB
    plt.title(title+txt_data[0])  ##  Giving it a title ---> txt_data[0] --> Has number of object/guns in that image ---> So it will show the number of guns
    plt.show()   ## To show the image
    


# In[10]:


imgshow(119 , title="Number of Guns in the Photo : ")


# In[11]:


import os


# In[25]:


class Gun_Data(Dataset):

    def __init__(self,root):
        self.image_path = root+"Images/"
        self.labels_path = root+"Labels/"

        self.img_name = [img for img in sorted(os.listdir(self.image_path))]
        self.label_name = [label for label in sorted(os.listdir(self.labels_path))]

    def __getitem__(self,idx):
        image_path =  os.path.join(self.image_path , str(self.img_name[idx]))
        image = cv2.imread(image_path)
        img_rgb = cv2.cvtColor(image,cv2.COLOR_BGR2RGB).astype(np.float32)

        img_res = img_rgb/255
        img_res = torch.as_tensor(img_res).permute(2,0,1)

        label_name  = self.img_name[idx][:-4] + "txt"
        label_path = os.path.join(self.labels_path , str(label_name))

        with open(label_path,"r") as label_file:
            l_count = int(label_file.readline())
            box=[]
            for i in range(l_count):
                box.append(list(map(int,label_file.readline().split())))
                
        target={}
        area=[]
        labels=[]

        for i in range(len(box)):
            a = (box[i][2] - box[i][0]) * (box[i][3] -  box[i][1])
            area.append(a)

        for i in range(len(box)):
            labels.append(1)

        target["boxes"] = torch.as_tensor(box)
        target["area"] =  torch.as_tensor(area)
        target["image_id"] = torch.as_tensor([idx])
        target["labels"] = torch.as_tensor(labels , dtype=torch.int64)

        img_res = img_res.to(device)
        for key in target:
            if isinstance(target[key] , torch.Tensor):
                target[key] = target[key].to(device)

        return img_res,target

    def __len__(self):
        return len(self.img_name)
    


# In[27]:


class Model:
    def __init__(self,num):
        self.num = num
        self.model = self.create_model()

    def create_model(self):
        model = fasterrcnn_resnet50_fpn(pretrained=True)

        in_features = model.roi_heads.box_predictor.cls_score.in_features

        model.roi_heads.box_predictor = FastRCNNPredictor(in_features , self.num)

        return model

    def compiler(self,optimizer):
        self.optimizer = optimizer

    def train(self,train_data,val_data):
        for epoch in tqdm(range(num_epoch)):
            self.model = self.model.to(device)

            train_loss=0
            self.model.train()

            for img,target in train_data:
                loss_dic = self.model(img,target)
                loss = sum(loss for loss in loss_dic.values())

                self.optimizer.zero_grad()
                loss.backward()

                self.optimizer.step()
                train_loss += loss
                
            print(f"Epoch : {epoch+1} | Train loss : {train_loss}")


# In[28]:


from torch.utils.data import random_split


# In[29]:


rcnn = Model(2)

model = rcnn.model

optimizer = optim.Adam(model.parameters() , lr=0.0001)

num_epoch = 30

rcnn.compiler(optimizer)

def collate_fn(batch):
    return tuple(zip(*batch))

dataset = Gun_Data("/kaggle/input/guns-object-detection/")

train_size = int(0.8*len(dataset))
val_size = len(dataset) - train_size

train_dataset , val_dataset = random_split(dataset , [train_size,val_size])

train_loader = DataLoader(train_dataset , batch_size=3 , shuffle=True , num_workers=0 , collate_fn = collate_fn)
val_loader = DataLoader(val_dataset , batch_size=3 , shuffle=False , num_workers=0 , collate_fn = collate_fn)


# In[30]:


rcnn.train(train_loader , val_loader)


# In[31]:


def test(data , number=random.randint(1,334)):
    img,target = data[number]
    model.eval()

    predictions = model([img])

    predictions = [{k:v.to(device) for k,v in t.items()} for t in predictions]

    return predictions,target,img


# In[32]:


def apply_nms(orig_predictions , iou_threshold=None):
    
    keep = torchvision.ops.nms(orig_predictions["boxes"],orig_predictions["scores"] , iou_threshold)

    final_predictions = orig_predictions
    final_predictions["boxes"] = final_predictions["boxes"][keep]
    final_predictions["scores"] = final_predictions["scores"][keep]
    final_predictions["labels"] = final_predictions["labels"][keep]

    return final_predictions


# In[33]:


def torch_to_pil(img):
    return torchtrans.ToPILImage()(img).convert('RGB')


# In[45]:


def plot_img_bbox(img,target,size=5):
    img_cv = cv2.cvtColor(np.array(img) , cv2.COLOR_RGB2BGR)

    for box in target["boxes"]:
        x,y,width,height = box.tolist()
        cv2.rectangle(img_cv , (int(x) , int(y)) , (int(x+width) , int(y+height)) , (0,0,255) ,2)

    aspect_ratio= img_cv.shape[0] / img_cv.shape[1]

    plt.figure(figsize=(size+aspect_ratio , size))
    plt.imshow(cv2.cvtColor(img_cv , cv2.COLOR_BGR2RGB))
    plt.show()


# In[53]:


predictions,target , img = test(dataset,number=1)


# In[54]:


nms_prediction = apply_nms(predictions[0] , iou_threshold=0.7)


# In[56]:


nms_prediction


# In[57]:


from torchvision import transforms as torchtrans


# In[58]:


plot_img_bbox(torch_to_pil(img),target)


# In[59]:


plot_img_bbox(torch_to_pil(img),nms_prediction)


# In[ ]:




