#
# Copyright 2019-Present Sonatype Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# encoding: utf-8

from typing import Dict
from unittest import TestCase

from cyclonedx.model.component import Component

from jake._internal.parsers.conda import CondaListExplicitParser


EXPLICIT_LIST = """# This file may be used to create an environment using:
# $ conda create --name <env> --file <this file>
# platform: linux-64
@EXPLICIT
https://conda.anaconda.org/conda-forge/linux-64/_libgcc_mutex-0.1-conda_forge.tar.bz2
https://conda.anaconda.org/conda-forge/noarch/conda-package-handling-2.2.0-pyh38be061_0.conda
https://repo.anaconda.com/pkgs/main/linux-64/scikit-learn-1.3.0-py311h1128e8f_0.conda
https://conda.anaconda.org/conda-forge/linux-64/libgcc-ng-13.2.0-h807b86a_3.conda
https://conda.anaconda.org/conda-forge/noarch/urllib3-1.26.15-pyhd8ed1ab_0.conda
"""


class TestCondaListExplicitParser(TestCase):

    def _components(self, content: str) -> Dict[str, Component]:
        return {c.name: c for c in CondaListExplicitParser(content).get_components()}

    def test_hyphenated_package_names_are_kept_whole(self) -> None:
        components = self._components(EXPLICIT_LIST)

        self.assertEqual(
            {'_libgcc_mutex', 'conda-package-handling', 'scikit-learn', 'libgcc-ng', 'urllib3'},
            set(components.keys()))

    def test_version_is_the_segment_before_the_build_string(self) -> None:
        components = self._components(EXPLICIT_LIST)

        self.assertEqual('2.2.0', components['conda-package-handling'].version)
        self.assertEqual('1.3.0', components['scikit-learn'].version)
        self.assertEqual('13.2.0', components['libgcc-ng'].version)
        self.assertEqual('0.1', components['_libgcc_mutex'].version)

    def test_purl_uses_full_name_and_version(self) -> None:
        components = self._components(EXPLICIT_LIST)

        self.assertEqual('pkg:conda/conda-package-handling@2.2.0', str(components['conda-package-handling'].purl))
        self.assertEqual('pkg:conda/urllib3@1.26.15', str(components['urllib3'].purl))

    def test_comments_and_directives_are_skipped(self) -> None:
        self.assertEqual(5, len(CondaListExplicitParser(EXPLICIT_LIST).get_components()))
