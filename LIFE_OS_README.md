# LIFE-OS: Multi-Agent Architecture with Google ADK

A comprehensive multi-agent system for life management built with Python and Google's Agent Development Kit (ADK) concepts, designed for Kaggle notebooks.

## Overview

LIFE-OS is an intelligent personal assistant system that uses multiple specialized AI agents working together to help you manage different aspects of your life. Each agent is an expert in its domain and can communicate with other agents to provide holistic recommendations.

## Architecture

### Multi-Agent System

The system consists of 6 specialized agents:

1. **Orchestrator Agent**: Central coordinator that manages all other agents and routes requests
2. **Health Agent**: Manages health tracking, fitness goals, nutrition, and wellness recommendations
3. **Finance Agent**: Handles budget tracking, expense analysis, and financial planning
4. **Productivity Agent**: Manages tasks, schedules, and productivity optimization
5. **Learning Agent**: Tracks learning goals, recommends resources, and manages knowledge acquisition
6. **Social Agent**: Manages relationships, events, and social connections

### Key Features

- **Agent-to-Agent Communication**: Sophisticated message passing system with priority levels
- **Event-Driven Architecture**: Asynchronous processing of requests and responses
- **State Management**: Each agent maintains its own state with real-time updates
- **Natural Language Processing**: Integration with Google's Gemini API for intelligent responses
- **Collaborative Decision Making**: Agents work together to provide comprehensive recommendations
- **Analytics Dashboard**: Real-time metrics and insights across all life areas
- **Data Persistence**: Export/import functionality for saving your data

## Technology Stack

- **Python 3.10+**
- **Google Generative AI (Gemini)**: For natural language understanding and generation
- **Pydantic**: Data validation and settings management
- **Asyncio**: Asynchronous agent communication
- **Kaggle Notebooks**: Cloud-based execution environment

## Installation

### For Kaggle Notebooks

1. **Upload the notebook** `life_os_multi_agent.ipynb` to Kaggle
2. **Add your Google API Key** as a secret:
   - Go to Add-ons → Secrets
   - Add a new secret named `GOOGLE_API_KEY`
   - Paste your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
3. **Run all cells** in the notebook

### For Local Development

```bash
# Clone the repository
git clone <repository-url>
cd life-os-multi-agent

# Install dependencies
pip install google-genai google-generativeai langchain langchain-google-genai python-dotenv pydantic

# Set up your API key
export GOOGLE_API_KEY="your_api_key_here"

# Run the notebook
jupyter notebook life_os_multi_agent.ipynb
```

## Usage

### Basic Usage

```python
# Initialize the LIFE-OS system
life_os = LifeOS()

# Natural language interaction
response = await life_os.chat("How can I improve my fitness routine?")
print(response)

# Direct agent interaction
result = await life_os.direct_agent_action('health', {
    'action': 'log_steps',
    'steps': 5000
})
```

### Agent-Specific Actions

#### Health Agent
```python
# Log health data
await life_os.direct_agent_action('health', {
    'action': 'log_steps',
    'steps': 5000
})

await life_os.direct_agent_action('health', {
    'action': 'log_water',
    'glasses': 8
})

# Get health summary
summary = await life_os.direct_agent_action('health', {
    'action': 'get_summary'
})
```

#### Finance Agent
```python
# Add expense
await life_os.direct_agent_action('finance', {
    'action': 'add_expense',
    'category': 'groceries',
    'amount': 150.50
})

# Set budget
await life_os.direct_agent_action('finance', {
    'action': 'set_budget',
    'category': 'groceries',
    'amount': 500
})

# Get financial summary
summary = await life_os.direct_agent_action('finance', {
    'action': 'get_summary'
})
```

#### Productivity Agent
```python
# Create task
await life_os.direct_agent_action('productivity', {
    'action': 'create_task',
    'title': 'Complete project proposal',
    'priority': 'high'
})

# Complete task
await life_os.direct_agent_action('productivity', {
    'action': 'complete_task',
    'task_id': 1
})

# Get all tasks
tasks = await life_os.direct_agent_action('productivity', {
    'action': 'get_tasks'
})
```

#### Learning Agent
```python
# Add skill
await life_os.direct_agent_action('learning', {
    'action': 'add_skill',
    'skill': 'Python Programming',
    'level': 'intermediate'
})

# Track course progress
await life_os.direct_agent_action('learning', {
    'action': 'track_progress',
    'course': 'Advanced Python',
    'progress': 65
})
```

#### Social Agent
```python
# Add contact
await life_os.direct_agent_action('social', {
    'action': 'add_contact',
    'name': 'Alice Johnson',
    'relationship': 'colleague'
})

# Schedule event
await life_os.direct_agent_action('social', {
    'action': 'schedule_event',
    'name': 'Weekend Hiking Trip',
    'date': '2025-12-01',
    'attendees': ['Alice', 'Bob']
})
```

## Architecture Details

### Message System

Messages between agents follow a structured format:

```python
@dataclass
class Message:
    sender: str              # Agent ID of sender
    receiver: str            # Agent ID of receiver
    msg_type: MessageType    # REQUEST, RESPONSE, NOTIFICATION, QUERY, UPDATE
    content: Dict[str, Any]  # Message payload
    timestamp: datetime      # When message was created
    priority: Priority       # LOW, MEDIUM, HIGH, URGENT
    message_id: str         # Unique message identifier
```

### Agent Communication Flow

1. User sends request to Orchestrator
2. Orchestrator identifies relevant agent(s)
3. Orchestrator creates and routes message
4. Target agent processes message
5. Agent generates response (optionally using Gemini)
6. Response sent back through Orchestrator
7. Result returned to user

### State Management

Each agent maintains its own state:

```python
@dataclass
class AgentState:
    agent_id: str
    status: str              # idle, busy, waiting
    data: Dict[str, Any]     # Agent-specific data
    last_updated: datetime   # Last state change timestamp
```

## Examples

### Example 1: Morning Routine Planning

```python
# Ask for a comprehensive morning routine
response = await life_os.chat(
    "Create a morning routine that includes exercise, healthy breakfast, and productive work start"
)
```

### Example 2: Budget Analysis

```python
# Log expenses throughout the day
await life_os.direct_agent_action('finance', {
    'action': 'add_expense',
    'category': 'transportation',
    'amount': 25.00
})

# Get budget analysis
response = await life_os.chat("Analyze my spending and provide budget recommendations")
```

### Example 3: Collaborative Planning

```python
# Get insights from multiple agents
response = await life_os.chat(
    "Help me balance work deadlines, exercise goals, and social commitments this week"
)
```

## Analytics Dashboard

The system includes a comprehensive analytics dashboard:

```python
# Create and display analytics
create_analytics_dashboard()
```

Output includes:
- Health metrics (steps, water, sleep, workouts)
- Financial metrics (expenses, budget, savings)
- Productivity metrics (tasks, completion rate)
- Learning metrics (skills, courses, progress)
- Social metrics (contacts, events)

## Data Export

Export all your LIFE-OS data:

```python
# Export to JSON
export_file, export_data = export_life_os_data()

# Data includes:
# - All agent states
# - Historical data
# - Analytics metrics
# - Conversation history
```

## Customization

### Adding New Agents

To add a new agent:

1. Extend the `BaseAgent` class
2. Implement required methods
3. Register with orchestrator
4. Add routing logic

```python
class CustomAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="custom_agent",
            name="Custom Manager",
            description="expert in custom domain"
        )

    def _register_handlers(self):
        self.message_handlers[MessageType.REQUEST] = self.handle_request

    async def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        # Implement custom logic
        pass
```

### Extending Agent Capabilities

Add new actions to existing agents by extending their `process_request` method:

```python
# In HealthAgent
elif action == "log_workout":
    workout = {
        "type": request.get("workout_type"),
        "duration": request.get("duration"),
        "intensity": request.get("intensity")
    }
    self.health_data["workout_log"].append(workout)
    return {"status": "success", "workout": workout}
```

## Best Practices

1. **API Key Security**: Always use Kaggle secrets for API keys
2. **Rate Limiting**: Be mindful of Gemini API rate limits
3. **Data Privacy**: Don't share personal data in public notebooks
4. **Error Handling**: Always check response status
5. **State Management**: Regularly export data to prevent loss

## Troubleshooting

### API Key Issues
```python
# Verify API key is loaded
try:
    from kaggle_secrets import UserSecretsClient
    user_secrets = UserSecretsClient()
    api_key = user_secrets.get_secret("GOOGLE_API_KEY")
    print("API key loaded successfully")
except Exception as e:
    print(f"Error: {e}")
```

### Agent Communication Issues
```python
# Check agent registration
print(life_os.orchestrator.agents.keys())

# Verify message routing
print(life_os.get_summary())
```

## Limitations

- Requires Google API key for full functionality
- Natural language processing depends on Gemini API availability
- In-memory storage (data lost when notebook restarts)
- Rate limits apply to API calls

## Future Enhancements

- [ ] Persistent storage with database integration
- [ ] Web interface or REST API
- [ ] Mobile app integration
- [ ] Advanced ML for personalized recommendations
- [ ] Integration with external services (Google Calendar, Fitbit, etc.)
- [ ] Multi-user support with authentication
- [ ] Data visualization with charts and graphs
- [ ] Voice interface integration
- [ ] Automated scheduling and reminders
- [ ] Advanced analytics and insights

## Contributing

Contributions are welcome! Areas for improvement:
- Additional specialized agents
- Enhanced agent collaboration patterns
- Better error handling
- Performance optimizations
- Documentation improvements
- Test coverage

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Google Generative AI team for Gemini API
- Kaggle for providing the notebook platform
- Agent Development Kit (ADK) concepts and patterns

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the Kaggle notebook comments
- Review the inline documentation in the notebook

## Version History

- **v1.0.0** (2025-11-15): Initial release
  - 6 specialized agents
  - Orchestrator system
  - Message passing framework
  - Gemini integration
  - Analytics dashboard
  - Data export functionality

---

Built with Python and Google's Generative AI
