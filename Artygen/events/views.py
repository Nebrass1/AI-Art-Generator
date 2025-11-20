from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from accounts import models
import base64
from django.core.files.base import ContentFile
from .models import Event
from .forms import EventForm
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView
from django.contrib import messages
from gallery.models import Gallery  # Import the Gallery model
from .utils import is_image_appropriate  # Import the utility function
from .event_description_generator import get_event_description_generator
from .multimodal_generator import get_multimodal_event_generator

@login_required
def event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.cleaned_data.get('image')
            
            # Check for AI-generated image from multi-modal generation
            generated_image_filename = request.POST.get('generated_image_filename')
            if generated_image_filename and 'generated_image' in request.session:
                try:
                    # Retrieve the generated image from session
                    image_data = request.session['generated_image']
                    if image_data['filename'] == generated_image_filename:
                        # Decode the base64 image
                        
                        image_content = base64.b64decode(image_data['content'])
                        image_file = ContentFile(image_content, name=generated_image_filename)
                        
                        # Use the generated image as the event image
                        image = image_file
                        
                        # Clean up session data
                        del request.session['generated_image']
                        
                        messages.success(request, 'Using AI-generated image for the event!')
                except Exception as e:
                    messages.warning(request, f'Could not use generated image: {str(e)}')
            
            # Validate image using NudeNet (both uploaded and generated)
            if image and not is_image_appropriate(image):
                messages.error(request, "Inappropriate content detected in the image. Please upload a different image or regenerate.")
                galleries = Gallery.objects.all()  # Fetch all galleries
                return render(request, 'events/event_form.html', {'form': form,'galleries': galleries})

            # Proceed to save the event
            event = form.save(commit=False)
            event.creator = request.user  # Set the creator as the logged-in user
            
            # Set the image (uploaded or generated)
            if image:
                event.image = image
                
            event.save()
            messages.success(request, 'Event created successfully!')
            return redirect('event_list')
    else:
        form = EventForm()

    galleries = Gallery.objects.all()  # Fetch all galleries
    return render(request, 'events/event_form.html', {'form': form, 'galleries': galleries})
    
@login_required
def event_update(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            image = form.cleaned_data.get('image')
            
            # Validate image using NudeNet
            if image and not is_image_appropriate(image):
                messages.error(request, "Inappropriate content detected in the uploaded image.")
                return render(request, 'events/event_form.html', {'form': form})

            # Proceed to save the event if the image is appropriate
            form.save()
            messages.success(request, 'Event updated successfully!')
            return redirect('event_list')
    else:
        form = EventForm(instance=event)

    galleries = Gallery.objects.all()  # Fetch all galleries
    return render(request, 'events/event_form.html', {'form': form, 'galleries': galleries})  # Pass galleries to the template

@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted successfully.')  # Add success message
        return redirect('event_list')
    return render(request, 'events/event_confirm_delete.html', {'event': event})

class EventListView(ListView):
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'

class EventDetailView(DetailView):
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'
    
@login_required
def generate_event_description(request):
    """
    View to generate an event description with AI via AJAX (text only - legacy)
    """
    if request.method == 'POST':
        title = request.POST.get('title', '')
        event_type = request.POST.get('event_type', '')
        location = request.POST.get('location', '')
        date = request.POST.get('date', '')
        capacity = request.POST.get('capacity', '')
        tone = request.POST.get('tone', 'professional')

        # Basic validation
        if not title or not event_type:
            return JsonResponse({'success': False, 'error': 'Title and event type are required'})

        try:
            capacity = int(capacity) if capacity else 0
        except ValueError:
            capacity = 0

        # Generate the description
        generator = get_event_description_generator()
        creator_name = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username

        result = generator.generate_description(
            title=title,
            event_type=event_type,
            location=location,
            date=date,
            capacity=capacity,
            creator_name=creator_name,
            tone=tone
        )

        if result['success']:
            return JsonResponse({'success': True, 'description': result['description']})
        else:
            return JsonResponse({'success': False, 'error': result['error']})

    return JsonResponse({'success': False, 'error': 'Method not allowed'})


@login_required 
def generate_multimodal_event(request):
    """
    NEW: Multi-modal generation - Creates both description AND image from single input
    Input: Text prompt with event details
    Output: Generated description + Generated image
    """
    if request.method == 'POST':
        title = request.POST.get('title', '')
        event_type = request.POST.get('event_type', '')
        location = request.POST.get('location', '')
        date = request.POST.get('date', '')
        capacity = request.POST.get('capacity', '')
        tone = request.POST.get('tone', 'professional')

        # Basic validation
        if not title or not event_type:
            return JsonResponse({
                'success': False, 
                'error': 'Title and event type are required for multi-modal generation'
            })

        try:
            capacity = int(capacity) if capacity else 0
        except ValueError:
            capacity = 0

        # Generate both description AND image
        generator = get_multimodal_event_generator()
        creator_name = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username

        result = generator.generate_multimodal_event(
            title=title,
            event_type=event_type,
            location=location,
            date=date,
            capacity=capacity,
            creator_name=creator_name,
            tone=tone
        )

        # Prepare response
        response_data = {
            'overall_success': result['overall_success'],
            'text_success': result['text_success'],
            'image_success': result['image_success'],
        }

        # Add description if text generation succeeded
        if result['text_success']:
            response_data['description'] = result['description']
        else:
            response_data['text_error'] = result['text_error']

        # Add image info if image generation succeeded
        if result['image_success']:
            # For security, we'll return image info but handle file separately
            response_data['image_generated'] = True
            response_data['image_filename'] = result['image_file'].name
            
            # Store image file in session for retrieval
            # In production, you'd want to save this properly
            request.session['generated_image'] = {
                'filename': result['image_file'].name,
                'content': base64.b64encode(result['image_file'].read()).decode('utf-8')
            }
        else:
            response_data['image_error'] = result['image_error']

        # Handle errors gracefully
        if not result['overall_success']:
            errors = []
            if result['text_error']:
                errors.append(f"Text: {result['text_error']}")
            if result['image_error']:
                # Make image errors less critical-sounding
                if "temporarily unavailable" in result['image_error']:
                    response_data['image_warning'] = result['image_error']
                else:
                    errors.append(f"Image: {result['image_error']}")
            
            if errors:
                response_data['error'] = " | ".join(errors)

        return JsonResponse(response_data)

    return JsonResponse({'success': False, 'error': 'Method not allowed'})

@login_required
def my_events_view(request):
    query = request.GET.get('q', '')
    events = Event.objects.all()

    if query:
        events = events.filter(
            models.Q(title__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(location__icontains=query) |
            models.Q(event_type__icontains=query)
        )

    return render(request, 'events/my_events.html', {'events': events, 'request': request})
