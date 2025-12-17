# CODE2K26 Registration System - Architecture Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Public Registration Workflow](#public-registration-workflow)
3. [Admin Management Workflow](#admin-management-workflow)
4. [System Architecture](#system-architecture)
5. [Key Integration Points](#key-integration-points)
6. [Database Schema](#database-schema)
7. [API Endpoints](#api-endpoints)
8. [Summary](#summary)

## System Overview

The CODE2K26 Registration System is a full-stack web application built with Django REST Framework backend and React frontend. It enables schools to register participants for coding events and provides administrative tools for managing registrations.

### Technology Stack
- **Backend**: Django REST Framework (Python)
- **Frontend**: React.js with functional components and hooks
- **Database**: SQLite (with option for PostgreSQL in production)
- **API**: RESTful architecture with JSON payloads
- **Authentication**: Simple password-based admin authentication
- **Integrations**: Email notifications, Google Sheets sync, PDF generation

## Public Registration Workflow

```mermaid
graph TD
    A[User starts registration] --> B[School Information Step]
    B --> C[Event Selection Step]
    C --> D[Participant Information Steps]
    D --> E[Submit Registration]
    E --> F[System validates data]
    F -->|Success| G[Generate registration ID & school code]
    G --> H[Create registration record]
    H --> I[Create participant records]
    I --> J[Send confirmation email]
    J --> K[Sync to Google Sheets]
    K --> L[Display success page with registration ID]
    F -->|Error| M[Show validation errors]
    M --> B
```

### Step-by-Step Process:

1. **School Information Collection**:
   - School name, email, teacher name, and mobile number
   - Input validation for required fields and formats
   - Email format validation and mobile number regex validation

2. **Event Selection**:
   - Display available events from database
   - Users select one or more events to participate in
   - Each event has participant limits enforced

3. **Participant Information**:
   - For each selected event, collect participant names
   - Dynamic form generation based on selected events
   - Validation against event participant limits

4. **Registration Submission**:
   - Data validation on both client and server
   - Transactional database operations
   - Automatic generation of registration ID and school code
   - Email confirmation sent asynchronously
   - Google Sheets synchronization

## Admin Management Workflow

```mermaid
graph TD
    A[Admin Login] --> B[Authentication Check]
    B -->|Success| C[Dashboard View]
    C --> D[Registration List]
    D --> E[Search & Filter]
    E --> F[View Registration Details]
    F --> G[Edit Registration]
    G --> H[Update Database]
    H --> I[Send Update Email]
    I --> J[Sync to Google Sheets]
    D --> K[Delete Registration]
    K --> L[Remove from Database]
    L --> M[Remove from Google Sheets]
    D --> N[Download PDF]
    N --> O[Generate PDF Report]
```

### Admin Capabilities:

1. **Authentication**: Simple password-based login system
2. **Registration Management**:
   - View all registrations with pagination
   - Search by registration ID, school code, name, or email
   - Edit existing registrations
   - Delete registrations
   - Download PDF reports
3. **Data Export**: Google Sheets synchronization for all operations
4. **Email Notifications**: Automatic emails for updates and deletions

## System Architecture

```mermaid
graph TD
    subgraph Frontend
        A[React Components] --> B[Registration Wizard]
        A --> C[Admin Dashboard]
        A --> D[API Service]
    end
    
    subgraph Backend
        E[Django REST Framework] --> F[API Views]
        E --> G[Serializers]
        E --> H[Models]
        E --> I[Permissions]
    end
    
    subgraph Database
        J[SQLite] --> K[Registration]
        J --> L[Event]
        J --> M[Participant]
    end
    
    subgraph Integrations
        N[Email Service] --> O[SMTP]
        P[Google Sheets] --> Q[Sheets API]
        R[PDF Generator] --> S[WeasyPrint]
    end
    
    D -->|HTTP| E
    F -->|CRUD| J
    G -->|Validation| J
    H -->|Schema| J
    E -->|Email| N
    E -->|Sync| P
    E -->|PDF| R
```

### Component Architecture:

1. **Frontend Components**:
   - Registration Wizard: Multi-step form with validation
   - Admin Dashboard: Registration management interface
   - UI Components: Reusable buttons, inputs, loaders

2. **Backend Services**:
   - API Views: RESTful endpoints for CRUD operations
   - Serializers: Data validation and transformation
   - Models: Database schema and business logic
   - Permissions: Access control for admin vs public

3. **Database Layer**:
   - SQLite database with optimized indexes
   - Three main tables: Event, Registration, Participant
   - Foreign key relationships for data integrity

4. **Integration Services**:
   - Email Service: SMTP-based notifications
   - Google Sheets: Real-time data synchronization
   - PDF Generation: Dynamic report creation

## Key Integration Points

### 1. Frontend-Backend Communication
- RESTful API using Axios HTTP client
- JSON data format for all requests/responses
- Error handling with standardized error messages
- Authentication via Bearer tokens for admin operations

### 2. Database Operations
- Django ORM for database interactions
- Transactional operations for data integrity
- Optimized queries with prefetch_related
- Automatic ID generation for registrations and school codes

### 3. Email Notifications
- SMTP-based email service
- HTML email templates for registration confirmations
- Asynchronous sending to avoid blocking user flow
- Error logging for failed email deliveries

### 4. Google Sheets Integration
- Real-time synchronization of registration data
- Non-blocking operations with error handling
- Automatic updates on create, update, and delete
- Configurable spreadsheet ID and credentials

### 5. PDF Generation
- Dynamic PDF creation using WeasyPrint
- HTML templates for consistent formatting
- Download functionality for admin users
- Error handling for missing dependencies

## Database Schema

```mermaid
classDiagram
    class Event {
        +id: int
        +name: string
        +code: string
        +max_participants: int
        +is_active: boolean
        +created_at: datetime
        +updated_at: datetime
    }
    
    class Registration {
        +id: int
        +registration_id: string
        +school_code: string
        +school_name: string
        +school_email: string
        +teacher_name: string
        +teacher_mobile: string
        +created_at: datetime
        +updated_at: datetime
    }
    
    class Participant {
        +id: int
        +registration: Registration
        +event: Event
        +name: string
        +order: int
    }
    
    Registration "1" -- "0..*" Participant
    Event "1" -- "0..*" Participant
```

### Database Indexes:
- Registration: registration_id, school_code, school_email, created_at
- Event: is_active
- Participant: registration + event (composite index)

## API Endpoints

### Public Endpoints:
- `GET /api/events/` - List available events
- `POST /api/register/` - Create new registration
- `GET /api/register/{registration_id}/` - Retrieve registration by ID
- `PUT /api/register/{registration_id}/` - Update registration (public access)

### Admin Endpoints:
- `POST /api/admin/login/` - Admin authentication
- `GET /api/admin/registrations/` - List all registrations
- `GET /api/admin/search/` - Search registrations
- `DELETE /api/register/{id}/` - Delete registration (admin only)
- `PUT /api/register/{id}/` - Update registration (admin access by numeric ID)
- `GET /api/admin/registrations/{id}/pdf/` - Download PDF

## Performance Considerations

### Frontend Optimizations:
- Code splitting with React.lazy()
- Memoization of expensive components
- Debounced search inputs
- Pagination for large lists
- Optimistic UI updates

### Backend Optimizations:
- Database indexing on frequently queried fields
- Selective serialization (only needed fields)
- Query optimization with select_related/prefetch_related
- Caching for static data (events list)
- Rate limiting for public endpoints

### Integration Optimizations:
- Asynchronous email sending
- Non-blocking Google Sheets sync
- Background task processing for heavy operations

## Security Features

### Authentication & Authorization:
- Admin-only access to management endpoints
- Bearer token authentication for admin operations
- Session management for web interface
- Rate limiting to prevent abuse

### Data Validation:
- Server-side validation for all inputs
- SQL injection prevention via ORM
- XSS protection with Django's built-in features
- CSRF protection for web forms

### Configuration Security:
- Environment variables for sensitive data
- Secure secret key management
- HTTPS enforcement in production
- Secure headers configuration

## Monitoring & Logging

### Application Logging:
- Registration events (create, update, delete)
- Admin actions and authentication
- Integration failures (email, sheets, PDF)
- Error tracking and debugging

### Performance Monitoring:
- API response times
- Database query performance
- Integration service availability
- User experience metrics

## Scalability Considerations

### Horizontal Scaling:
- Stateless API design for load balancing
- Database connection pooling
- CDN for static assets
- Microservices architecture ready

### Vertical Scaling:
- Efficient database queries
- Memory usage optimization
- CPU usage monitoring
- Storage optimization

## Summary

The CODE2K26 Registration System is a comprehensive solution for managing event registrations with the following key features:

### For Public Users:
- Multi-step registration wizard with validation
- Real-time feedback and error handling
- Confirmation emails with registration details
- Ability to update registrations using registration ID

### For Administrators:
- Secure login system
- Comprehensive registration management
- Search and filtering capabilities
- PDF report generation
- Data export to Google Sheets

### Technical Highlights:
- Clean separation of concerns with Django REST Framework
- React-based responsive frontend
- Robust data validation at all layers
- Asynchronous integrations for better performance
- Comprehensive error handling and logging
- Scalable architecture for future enhancements

The system is designed to handle high volumes of registrations while providing a smooth user experience for both public users and administrators. The modular architecture allows for easy maintenance and future feature additions.

---

**Last Updated:** December 17, 2025  
**Version:** 1.0  
**System:** CODE2K26 Registration System