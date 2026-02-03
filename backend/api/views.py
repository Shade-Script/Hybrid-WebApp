from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Avg, Count
from .models import Dataset, EquipmentData
from .serializers import DatasetSerializer, EquipmentDataSerializer
import pandas as pd
import io

class UploadView(APIView):
    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        if not file.name.endswith('.csv'):
             return Response({"error": "File must be a CSV"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create Dataset
            dataset = Dataset.objects.create(filename=file.name)
            
            # Read CSV
            df = pd.read_csv(file)
            
            # Basic validation of columns
            required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            if not all(col in df.columns for col in required_columns):
                 dataset.delete()
                 return Response({"error": f"Missing columns. Required: {required_columns}"}, status=status.HTTP_400_BAD_REQUEST)

            # Bulk create equipment data
            rows = []
            for _, row in df.iterrows():
                rows.append(EquipmentData(
                    dataset=dataset,
                    equipment_name=row['Equipment Name'],
                    equipment_type=row['Type'],
                    flowrate=row['Flowrate'],
                    pressure=row['Pressure'],
                    temperature=row['Temperature']
                ))
            EquipmentData.objects.bulk_create(rows)
            
            return Response({"id": dataset.id, "message": "Upload successful"}, status=status.HTTP_201_CREATED)

        except Exception as e:
            if 'dataset' in locals():
                dataset.delete()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class HistoryView(ListAPIView):
    queryset = Dataset.objects.order_by('-uploaded_at')
    serializer_class = DatasetSerializer

class DataView(ListAPIView):
    serializer_class = EquipmentDataSerializer

    def get_queryset(self):
        dataset_id = self.kwargs['id']
        return EquipmentData.objects.filter(dataset_id=dataset_id)

class SummaryView(APIView):
    def get(self, request, id):
        try:
            dataset = Dataset.objects.get(id=id)
            data = dataset.rows.all()
            
            total_count = data.count()
            avg_flowrate = data.aggregate(Avg('flowrate'))['flowrate__avg']
            avg_pressure = data.aggregate(Avg('pressure'))['pressure__avg']
            avg_temperature = data.aggregate(Avg('temperature'))['temperature__avg']
            
            # Distribution
            type_distribution = list(data.values('equipment_type').annotate(count=Count('equipment_type')))
            
            return Response({
                "dataset_id": dataset.id,
                "filename": dataset.filename,
                "total_count": total_count,
                "average_metrics": {
                    "flowrate": avg_flowrate,
                    "pressure": avg_pressure,
                    "temperature": avg_temperature
                },
                "type_distribution": type_distribution
            })
        except Dataset.DoesNotExist:
            return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)
