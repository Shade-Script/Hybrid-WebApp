from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import Dataset, EquipmentData
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io
from datetime import datetime

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_report(request, dataset_id):
    try:
        dataset = Dataset.objects.get(id=dataset_id)
    except Dataset.DoesNotExist:
        return HttpResponse("Dataset not found", status=404)

    # Calculate Stats
    equipment = EquipmentData.objects.filter(dataset=dataset)
    total_count = equipment.count()
    
    avg_flow = 0
    avg_press = 0
    avg_temp = 0
    
    if total_count > 0:
        avg_flow = sum(e.flowrate for e in equipment) / total_count
        avg_press = sum(e.pressure for e in equipment) / total_count
        avg_temp = sum(e.temperature for e in equipment) / total_count

    # Create PDF Buffer
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    
    # Title
    elements.append(Paragraph(f"Chemical Equipment Report", styles['Title']))
    elements.append(Paragraph(f"File: {dataset.filename}", styles['Heading2']))
    elements.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Stats
    elements.append(Paragraph("Summary Statistics", styles['Heading3']))
    stats_data = [
        ["Metric", "Value"],
        ["Total Equipment", str(total_count)],
        ["Average Flowrate", f"{avg_flow:.2f}"],
        ["Average Pressure", f"{avg_press:.2f}"],
        ["Average Temperature", f"{avg_temp:.2f}"],
    ]
    
    t_stats = Table(stats_data, colWidths=[200, 100])
    t_stats.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    elements.append(t_stats)
    elements.append(Spacer(1, 20))
    
    # Data Table (First 50 rows to keep it short)
    elements.append(Paragraph("Equipment Data (First 50 rows)", styles['Heading3']))
    
    data_table = [["Name", "Type", "Flow", "Pressure", "Temp"]]
    for e in equipment[:50]:
        data_table.append([
            e.equipment_name,
            e.equipment_type,
            str(e.flowrate),
            str(e.pressure),
            str(e.temperature)
        ])
        
    t_data = Table(data_table)
    t_data.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    
    elements.append(t_data)
    
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="report_{dataset_id}.pdf"'
    return response
