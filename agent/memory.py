"""Conversation memory management."""
from langgraph.checkpoint.postgres import PostgresSaver
from config.settings import settings
import atexit


class ConversationMemory:
    """Manages conversation memory for agents using PostgreSQL."""
    
    def __init__(self):
        # Initialize PostgreSQL checkpointer
        # PostgresSaver.from_conn_string() returns a context manager
        # We need to enter it and keep it open for the application lifetime
        db_url = settings.database_url
        self._checkpoint_context = PostgresSaver.from_conn_string(db_url)
        
        # Enter the context to get the actual PostgresSaver instance
        # This keeps the connection open for the application lifetime
        self.checkpointer = self._checkpoint_context.__enter__()
        
        # Setup checkpoint tables on initialization (idempotent)
        # This creates the necessary tables if they don't exist
        self.checkpointer.setup()
        
        # Register cleanup on exit
        atexit.register(self._cleanup)
        
        self.conversations: dict[str, dict] = {}
    
    def _cleanup(self):
        """Cleanup resources on exit."""
        try:
            # Exit the context manager to properly close connections
            if hasattr(self, '_checkpoint_context'):
                self._checkpoint_context.__exit__(None, None, None)
        except Exception:
            pass
    
    def get_checkpointer(self):
        """Get the checkpointer instance."""
        return self.checkpointer
    
    def get_config(self, conversation_id: str | None = None) -> dict:
        """Get configuration for agent invocation with thread_id."""
        if not conversation_id:
            import uuid
            conversation_id = str(uuid.uuid4())
        
        return {
            "configurable": {
                "thread_id": conversation_id,
            }
        }
    
    def get_conversation_id(self, config: dict) -> str | None:
        """Extract conversation_id from config."""
        return config.get("configurable", {}).get("thread_id")


# Global memory instance
memory_manager = ConversationMemory()
