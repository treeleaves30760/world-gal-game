"""File loaders accept strings and Paths without confusing missing and blank files."""
from pathlib import Path

import pytest
import yaml

from world_gal_game.core.cg_gallery_spec import CGGalleryManifest
from world_gal_game.core.chapter_spec import ChapterManifest
from world_gal_game.core.music_room_spec import MusicRoomManifest
from world_gal_game.core.variable_spec import VariableManifest
from world_gal_game.tavern.card import CharacterCard, Lorebook
from world_gal_game.tavern.expressions import ExpressionMemo
from world_gal_game.tavern.preset import Preset


@pytest.mark.parametrize('as_path', [str, Path])
def test_optional_files_keep_their_missing_and_blank_contracts(tmp_path, as_path):
    path = tmp_path / 'manifest.yaml'
    source = as_path(path)
    for present in (False, True):
        if present:
            path.write_text('# intentionally empty\n', encoding='utf-8')
        assert CGGalleryManifest.load(source).authored is present
        assert MusicRoomManifest.load(source).authored is present
        assert not ChapterManifest.load(source).chapters
        assert not VariableManifest.load(source).variables
        assert ExpressionMemo.load(source).path == path

    path.write_text('[bad', encoding='utf-8')
    for loader in (CGGalleryManifest, ChapterManifest, VariableManifest, ExpressionMemo):
        with pytest.raises(yaml.YAMLError):
            loader.load(source)


@pytest.mark.parametrize('loader', [CharacterCard, Lorebook, Preset])
def test_required_files_still_report_missing_paths(tmp_path, loader):
    with pytest.raises(FileNotFoundError):
        loader.load(str(tmp_path / 'absent.yaml'))
