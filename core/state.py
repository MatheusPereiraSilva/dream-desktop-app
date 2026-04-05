from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from core.conversation_manager import ConversationManager
from metrics import Metrics
from llm.base import LLMProvider
from llm import get_llm_provider
from dream.episodic_store import EpisodicStore
from dream.vector_index import VectorIndex
from dream.arm import AdaptiveRetentionMechanism
from dream.summarizer import Summarizer
from core.orchestrator import Orchestrator
from storage.conversations import ConversationStore

# =========================
# Flags
# =========================

@dataclass
class AppFlags:
    research_mode: bool = True
    debug_mode: bool = False


# =========================
# Global App State
# =========================

@dataclass
class AppState:
    # Core always available
    conversation_manager: ConversationManager
    metrics: Metrics
    conversation_store: Optional[ConversationStore] = None

    # Initialized later (after UI setup)
    llm_provider: Optional[LLMProvider] = None
    orchestrator: Optional[Orchestrator] = None
    summarizer: Optional[Summarizer] = None
    episodic_store: Optional[EpisodicStore] = None

    # User / model info
    user_name: Optional[str] = None
    llm_provider_name: Optional[str] = None
    model_name: Optional[str] = None

    # Runtime flags
    flags: AppFlags = field(default_factory=AppFlags)

    started_at: datetime = field(default_factory=datetime.utcnow)

    # =========================
    # Late initialization
    # =========================

    def initialize_llm(
        self,
        *,
        user_name: str,
        provider_name: str,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> None:
        """
        Initialize all cognitive components AFTER the UI setup.
        """

        # --- LLM ---
        llm = get_llm_provider(
            provider_name=provider_name,
            api_key=api_key,
            model=model,
            base_url=base_url,
        )

        # --- DREAM components ---
        episodic_store = EpisodicStore(session_only=True)
        vector_model = None if provider_name == "mock" else "paraphrase-multilingual-MiniLM-L12-v2"
        vector_index = VectorIndex(model_name=vector_model)
        for episodic_unit in episodic_store.list_all():
            vector_index.add(episodic_unit)

        arm = AdaptiveRetentionMechanism()
        summarizer = Summarizer(llm)

        # --- Orchestrator ---
        orchestrator = Orchestrator(
            llm_provider=llm,
            episodic_store=episodic_store,
            vector_index=vector_index,
            arm=arm,
            summarizer=summarizer,
            metrics=self.metrics,
            conversation_manager=self.conversation_manager,
        )

        # --- Commit to state ---
        self.user_name = user_name
        self.llm_provider = llm
        self.llm_provider_name = provider_name
        self.model_name = model

        self.summarizer = summarizer
        self.episodic_store = episodic_store
        self.orchestrator = orchestrator

    def shutdown(self) -> None:
        if self.conversation_store is not None:
            self.conversation_store.clear_all()
            self.conversation_store.close()
            self.conversation_store = None

        if self.episodic_store is not None:
            self.episodic_store.clear_all()
            self.episodic_store.close()
            self.episodic_store = None
