{
  description = "Development shell for spin-console";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  outputs = {nixpkgs, ...}: let
    system = "x86_64-linux";
    pkgs = nixpkgs.legacyPackages.${system};
    python = pkgs.python312; # same version as on the board
  in {
    devShells.${system}.default = pkgs.mkShell {
      packages = [
        python
        pkgs.uv
        pkgs.ruff
        pkgs.gcc
      ];

      # Always use the Python above, and never download another one
      env = {
        UV_PYTHON = "${python}/bin/python3.12";
        UV_PYTHON_DOWNLOADS = "never";
      };

      # Nix's Python sets this, and it would leak into uv's venv
      shellHook = ''
        unset PYTHONPATH
      '';
    };
  };
}
