from django.shortcuts import render
from django.http import Http404, JsonResponse 
from django.views.decorators.csrf import csrf_exempt
from .models import Guest ,Movie,Reservation
from rest_framework.decorators import api_view
from rest_framework import status ,filters
from .serializers import GuestSerializers ,MovieSerializers ,ReservationSerializers
from rest_framework.response import Response
from rest_framework.views import APIView
import json
from rest_framework  import generics , mixins ,viewsets
#1  without rest framework and no model query
#from django.http import JsonResponse
def no_rest_no_model(request):
    guests =[
        {
            'id':1,
            'name':"omar",
            'mobile':7456446
        },
         {
            'id':2,
            'name':"amar",
            'mobile':7456446
        }
    ]
    return JsonResponse(guests ,safe=False)

#2 no_rest_from_model
#from .models import Guest ,Movie,Reservation

def no_rest_from_model(request):
    #تطلعلي كل داتا 
    data=Guest.objects.all()
    response={
        'guests':list(data.values('name'))
    }
    return JsonResponse(response)

@csrf_exempt
def no_rest_from_model_post(request):
    if request.method == "POST":
        
            data = json.loads(request.body)
            Guest.objects.create(
                name=data['name'],
                mobile=data['mobile']   
            )
            return JsonResponse({"message": "تمت الإضافة بنجاح"})


#3 list -- Get
# creat =Post
#___________
#pk query  =get
#update =put
#delete =delete
#3 function based views

#3.1 GET POST
@api_view(['GET','POST'])
def FBV_LIST(request):
    #get
    if request.method =='GET':
        guests = Guest.objects.all()
        serializer =GuestSerializers(guests , many =True)
        return Response(serializer.data)


    #post
    elif request.method =='POST':
        serializer =GuestSerializers (data =request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data , status =status.HTTP_201_CREATED)
        return Response(status =status.HTTP_400_BAD_REQUEST)




#3.2 GET PUT DELETE
@api_view(['GET','PUT','DELETE'])
def FBV_PK(request ,pk):
    try:
       guest =Guest.objects.get(pk=pk)
    except Guest.DoesNotExist:
        return Response (status=status.HTTP_404_NOT_FOUND)
     #get
    if request.method =='GET':
        serializer =GuestSerializers(guest)
        return Response(serializer.data)


    #put
    if request.method =='PUT':
        serializer =GuestSerializers (guest ,data =request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data , status =status.HTTP_200_OK)
        return Response(serializer.errors , status =status.HTTP_400_BAD_REQUEST)
    #delete
    if request.method =='DELETE':
        guest.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


#CBV Class based views
#4.1 List and create == GET & POST
#from rest_framework.views import APIView
class CBV_List (APIView):
    def get(self ,request):
        guest =Guest.objects.all()
        serializer =GuestSerializers(guest ,many=True)
        return Response(serializer.data)

    def post(self ,request):
        serializer =GuestSerializers(data =request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data ,status=status.HTTP_201_CREATED
            )
        return Response(
            serializer.data ,status=status.HTTP_400_BAD_REQUEST
        )
    
    
#4.2 GET PUT DELETE
class CBV_pk(APIView):
    def get_object(self,pk):
        try:
            return Guest.objects.get(pk =pk)
        except Guest.DoesNotExist:
            raise Http404

    def get (self , request ,pk):
         guest =self.get_object(pk)
         
         serializer = GuestSerializers(guest)
         return Response(serializer.data)
    
    def put (self,request ,pk):
        guest =self.get_object(pk)
        serializer =GuestSerializers(guest ,data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors ,status= status.HTTP_400_BAD_REQUEST)
    
    def delete (self ,request ,pk):
         guest =self.get_object(pk)
         guest.delete()
         return Response(status= status.HTTP_204_NO_CONTENT)


#5 mixina and generics 
#5.1 List and create == GET POST 
class Mixins_List(mixins.ListModelMixin ,mixins.CreateModelMixin ,generics.GenericAPIView):
    queryset =Guest.objects.all()
    serializer_class =GuestSerializers 
    def get (self ,request):
        return self.list(request)
    def post(self ,request):
        return self.create(request)
    

#5.2 GET PUT DELETE
class Mixins_pk(mixins.RetrieveModelMixin ,mixins.UpdateModelMixin ,mixins.DestroyModelMixin ,generics.GenericAPIView):
    queryset =Guest.objects.all()
    serializer_class =GuestSerializers 
    def get (self ,request ,pk):
        return self.retrieve(request)
    def put(self ,request ,pk):
        return self.update(request)
    def delete(self ,request ,pk):
        return self.destroy(request)
    

#6 Generics 
#6.1 get and post
class Generics_list (generics.ListCreateAPIView):
    queryset =Guest.objects.all()
    serializer_class =GuestSerializers

#6.2 get put delete pk
class Generics_pk (generics.RetrieveUpdateDestroyAPIView):
    queryset=Guest.objects.all()
    serializer_class =GuestSerializers

#7 viewSet
class View_Gest(viewsets.ModelViewSet):
    queryset=Guest.objects.all()
    serializer_class =GuestSerializers
    filter_backends =[filters.SearchFilter]
    search_fields =['name']

class View_movi(viewsets.ModelViewSet):
    queryset=Movie.objects.all()
    serializer_class =MovieSerializers
class View_reservation(viewsets.ModelViewSet):
    queryset=Reservation.objects.all()
    serializer_class =ReservationSerializers


#find movie
@api_view(['GET'])
def find_move(request):
    movies =Movie.objects.filter(hall=request.data['hall'])
    serializer =MovieSerializers(movies ,many=True)
    return Response(serializer.data)

#create new reservation
@api_view(['POST'])
def create_reservation(request):
    movie= Movie.objects.get(hall=request.data['hall'] ,movie=request.data['movie'])
    guest =Guest()
    guest.name =request.data['name']
    guest.mobile =request.data['mobile']
    guest.save()
    reservation =Reservation()
    reservation.guest =guest
    reservation.movie =movie
    reservation.save()
    return Response(status=status.HTTP_201_CREATED)
