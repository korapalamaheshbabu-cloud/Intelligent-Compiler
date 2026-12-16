import os
import io
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf_report(analysis_data: dict) -> io.BytesIO:
    """Generates an official college project PDF report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a'),
        alignment=1  # Center
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#475569'),
        alignment=1
    )
    
    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )
    
    story = []
    
    # Header Banner
    story.append(Paragraph("INTELLIGENT COMPILER", title_style))
    story.append(Paragraph("Memory-Efficient Code Analysis & Performance Enhancement System", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#3b82f6'), spaceAfter=15))
    
    # Project & Execution Metadata Table
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lang = analysis_data.get("language", "c").upper()
    meta_data = [
        [Paragraph("<b>Target Language:</b> " + lang, body_style), Paragraph("<b>Timestamp:</b> " + timestamp, body_style)],
        [Paragraph(f"<b>Lines of Code:</b> {analysis_data.get('loc_before', 0)} → {analysis_data.get('loc_after', 0)}", body_style),
         Paragraph(f"<b>Optimizations Applied:</b> {analysis_data.get('optimizations_count', 0)}", body_style)]
    ]
    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))
    
    # 1. Executive Summary & Gains
    story.append(Paragraph("1. Executive Performance Summary", h2_style))
    
    mem_saved = analysis_data.get("memory_saved_bytes", 0)
    time_gain = analysis_data.get("time_reduction_pct", 0.0)
    speedup = analysis_data.get("speedup_factor", 1.0)
    
    summary_data = [
        ["Metric", "Original Program", "Optimized Program", "Improvement"],
        ["Execution Time", f"{analysis_data.get('exec_time_orig', 0.0):.3f} ms", f"{analysis_data.get('exec_time_opt', 0.0):.3f} ms", f"{time_gain}% ({speedup}x)"],
        ["Static Memory", f"{analysis_data.get('mem_allocated_before', 0)} Bytes", f"{analysis_data.get('mem_allocated_after', 0)} Bytes", f"{mem_saved} Bytes Saved"],
        ["Peak Memory RSS", f"{analysis_data.get('peak_mem_orig', 0.0):.1f} KB", f"{analysis_data.get('peak_mem_opt', 0.0):.1f} KB", f"{analysis_data.get('mem_reduction_pct', 0.0)}%"],
        ["Code Volume", f"{analysis_data.get('loc_before', 0)} LOC", f"{analysis_data.get('loc_after', 0)} LOC", f"{analysis_data.get('char_reduction_pct', 0.0)}% Char Reduction"]
    ]
    summary_table = Table(summary_data, colWidths=[130, 130, 130, 150])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f1f5f9')),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 15))
    
    # 2. Syntax Analysis
    story.append(Paragraph("2. Lexical & Syntax Analysis Results", h2_style))
    syntax_errors = analysis_data.get("syntax_errors", [])
    if not syntax_errors:
        story.append(Paragraph("<b>Status:</b> All brackets balanced. Valid statement structure detected with zero syntax errors.", body_style))
    else:
        err_rows = [["Line", "Type", "Diagnostic Message"]]
        for e in syntax_errors[:8]:
            err_rows.append([str(e.get("line", "-")), e.get("type", "SYNTAX_ERROR"), e.get("message", "")])
        err_table = Table(err_rows, colWidths=[40, 120, 380])
        err_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#dc2626')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#fca5a5')),
            ('FONTSIZE', (0,0), (-1,-1), 8),
        ]))
        story.append(err_table)
    story.append(Spacer(1, 15))
    
    # 3. Memory & Optimization Breakdown
    story.append(Paragraph("3. Compiler Optimization Highlights", h2_style))
    opts = analysis_data.get("optimizations", [])
    if not opts:
        story.append(Paragraph("Code was already optimal or no transformations were required.", body_style))
    else:
        opt_rows = [["Line", "Optimization Category", "Transformation Details"]]
        for o in opts[:12]:
            opt_rows.append([
                str(o.get("line", "-")),
                o.get("title", o.get("type", "OPTIMIZATION")),
                o.get("explanation", "")
            ])
        opt_table = Table(opt_rows, colWidths=[40, 160, 340])
        opt_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284c7')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#bae6fd')),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(opt_table)
        
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#94a3b8'), spaceAfter=10))
    story.append(Paragraph("Generated by Intelligent Compiler System • Comprehensive Academic Project Verification Report", subtitle_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer
