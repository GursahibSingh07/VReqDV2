from __future__ import annotations

import importlib
import inspect
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple, Union


ParserFactory = Callable[[Any], Any]


@dataclass(frozen=True)
class SceneBinding:
	name: str
	key: str
	parser: Optional[str] = None
	description: str = ""
	aliases: Tuple[str, ...] = ()


@dataclass
class SceneParserRegistry:
	bindings: Dict[str, SceneBinding] = field(default_factory=dict)
	parsers: Dict[str, ParserFactory] = field(default_factory=dict)

	def register_binding(self, binding: SceneBinding):
		self.bindings[self._normalize_key(binding.key)] = binding
		for alias in binding.aliases:
			self.bindings[self._normalize_key(alias)] = binding

	def register_parser(self, name: str, factory: ParserFactory):
		self.parsers[name] = factory

	def auto_register_parser(self, scene_key: str, parser_name: Optional[str] = None):
		module_name = parser_name or self._module_name(scene_key)
		module = importlib.import_module(f"parsers.{module_name}")
		parser = getattr(module, "parse", None)

		if parser is None:
			raise AttributeError(
				f"Parser module 'parsers.{module_name}' does not define a 'parse' function"
			)

		self.register_parser(module_name, parser)
		return parser

	def get_binding(self, scene_key: str):
		return self.bindings.get(self._normalize_key(scene_key))

	def get_parser(self, scene_key: str):
		binding = self.get_binding(scene_key)
		if binding is None:
			return None

		parser_name = binding.parser or self._module_name(binding.key)
		parser = self.parsers.get(parser_name)

		if parser is not None:
			return parser

		try:
			return self.auto_register_parser(binding.key, parser_name)
		except (ModuleNotFoundError, AttributeError):
			return None

	def process_key(
		self,
		scene_key: str,
		value: Any,
		scene: Optional[Mapping[str, Any]] = None,
	):
		binding = self.get_binding(scene_key)
		if binding is None:
			raise KeyError(f"No binding registered for scene key '{scene_key}'")

		parser = self.get_parser(scene_key)
		if parser is None:
			return {
				"binding": binding.name,
				"key": binding.key,
				"message": "Scene key found; parser binding pending.",
				"value": value,
			}

		return self._invoke_parser(parser, value, scene)

	def process_scene(
		self,
		scene: Mapping[str, Any],
		skip_missing: bool = True,
	) -> List[Any]:
		fragments: List[Any] = []

		for scene_key, value in scene.items():
			parser = self.get_parser(scene_key)

			if parser is None:
				if skip_missing:
					continue
				raise KeyError(f"No parser available for scene key '{scene_key}'")

			fragments.append(self.process_key(scene_key, value, scene))

		return fragments

	def load_bindings(self, bindings: List[Mapping[str, Any]]):
		for item in bindings:
			aliases = self._as_tuple(item.get("aliases", ()))
			scene_key = str(self._pick(item, "key", "scene_key", "name", "binding_name"))
			parser_name = self._pick(item, "parser", "parser_name", default=None)

			self.register_binding(
				SceneBinding(
					name=str(self._pick(item, "name", "binding_name", default=scene_key)),
					key=scene_key,
					parser=str(parser_name) if parser_name not in (None, "") else None,
					description=str(self._pick(item, "description", "details", default="")),
					aliases=aliases,
				)
			)

	def load_scene(self, scene: Mapping[str, Any], include_unknown: bool = True):
		for scene_key in scene.keys():
			if not include_unknown and self.get_binding(scene_key) is None:
				continue

			if self.get_binding(scene_key) is None:
				self.register_binding(
					SceneBinding(
						name=scene_key,
						key=scene_key,
						parser=self._module_name(scene_key),
					)
				)

		return self

	@staticmethod
	def _invoke_parser(
		parser: ParserFactory,
		value: Any,
		scene: Optional[Mapping[str, Any]] = None,
	):
		signature = inspect.signature(parser)
		positional_params = [
			param
			for param in signature.parameters.values()
			if param.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
		]
		has_varargs = any(
			param.kind == inspect.Parameter.VAR_POSITIONAL
			for param in signature.parameters.values()
		)

		if has_varargs or len(positional_params) >= 2:
			return parser(value, scene)

		return parser(value)

	@staticmethod
	def _pick(item: Mapping[str, Any], *keys: str, default: Any = None):
		for key in keys:
			if key in item:
				return item[key]
		return default

	@staticmethod
	def _as_tuple(value: Any):
		if isinstance(value, tuple):
			return tuple(str(alias) for alias in value)
		if isinstance(value, list):
			return tuple(str(alias) for alias in value)
		if value in (None, ""):
			return ()
		return (str(value),)

	@staticmethod
	def _module_name(scene_key: str):
		return str(scene_key).strip().lstrip("@_").replace("-", "_").lower()

	@staticmethod
	def _normalize_key(scene_key: str):
		return str(scene_key).strip()


def get_parser(key: str):
	try:
		module = importlib.import_module(f"parsers.{SceneParserRegistry._module_name(key)}")
		return getattr(module, "parse")
	except (ModuleNotFoundError, AttributeError):
		return None


def create_registry(
	bindings: Optional[List[Mapping[str, Any]]] = None,
	scene: Optional[Mapping[str, Any]] = None,
):
	registry = SceneParserRegistry()
	if bindings is not None:
		registry.load_bindings(bindings)
	if scene is not None:
		registry.load_scene(scene)
	return registry


def load_bindings_from_json(source: Union[str, Path]):
	path = Path(source)
	with path.open("r", encoding="utf-8") as handle:
		data = json.load(handle)

	registry = create_registry()

	if isinstance(data, Mapping):
		if "bindings" in data and isinstance(data["bindings"], list):
			registry.load_bindings(data["bindings"])
		elif "routes" in data and isinstance(data["routes"], list):
			registry.load_bindings(data["routes"])
		else:
			registry.load_scene(data)
	else:
		registry.load_bindings(data)

	return registry


def build_binding_map(
	bindings: Optional[List[Mapping[str, Any]]] = None,
	scene: Optional[Mapping[str, Any]] = None,
):
	return dict(create_registry(bindings=bindings, scene=scene).bindings)


def create_router(
	routes: Optional[List[Mapping[str, Any]]] = None,
	scene: Optional[Mapping[str, Any]] = None,
):
	return create_registry(bindings=routes, scene=scene)


def load_routes_from_json(source: Union[str, Path]):
	return load_bindings_from_json(source)


def build_route_map(
	routes: Optional[List[Mapping[str, Any]]] = None,
	scene: Optional[Mapping[str, Any]] = None,
):
	return build_binding_map(bindings=routes, scene=scene)
