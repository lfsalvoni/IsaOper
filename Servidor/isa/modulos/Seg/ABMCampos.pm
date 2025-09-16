#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	ABMCampos
# Ubicación:			Seg
# Descripción: 			Genera un obeto campo para ABM
# Version:				1.00
# Fecha de Release:		17 de Mayo de 2006
# Autor:				Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Retorna:	Referencia al Objeto.
#
#-----------------------------------------------------------------------------
# Tipos posibles:	
#			N - Numérico (Entero)
#			C - Cadena de Caracteres
#			E - Combo Armado (Enumeración)
#			D - Fecha 	(Sin implementar)
#			F - Numérico (Punto Flotante)
#			P - Password 
#			@ - Email
#			S - Serial
#			M - Memo Texto
#			H - Memo HTML
#-----------------------------------------------------------------------------
# Tipos camposposible:	N - Campo Normal
#						C - Campo Clave
#						D - Campo Descripcion
#-----------------------------------------------------------------------------
package Seg::ABMCampos;

use strict;

use CGI;
use Std::ComboOpciones;
use Std::ComboTabla;
use Seg::Config;
use CGI::Carp qw(fatalsToBrowser);
use Std::Fecha;

sub new {
	my $class	= shift;
	my $conexion= shift;
	my $id_entidad = shift;
	my $id_tabla = shift;
	my $id_campo = shift;
	
	my $object = {};

	bless $object, $class;
	
	$object->setproperty('CONEXION', $conexion);

	if ($id_entidad ne "") 
	  {
		my $query = Std::Query->new($conexion);
		$Std::Config::debugging_digikol->ShowOnDebug("query del campo: SELECT * FROM seg_cababmcampos WHERE id='$id_entidad' AND campo= '$id_campo' <br>");
		$query->queryrecord("SELECT * FROM seg_cababmcampos WHERE id='$id_entidad' AND campo= '$id_campo'");				
		my $valores = $query->getdatos();		

		if (!($valores->{'tipo'} =~ /^[NC\@SPMHFD]$/))
			{
				my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
			
				$mensaje->setusuario($object->getproperty('USUARIO'));
				$mensaje->settitulo('Error: Tipo de Campo Inválido');
				$mensaje->setcuerpo("<span class=\"titulonormalnegro\">El tipo de campo " . $valores->{'tipo'} . " del campo " . $valores->{'desccampo'} . " es inválido.<br>Contactese con el administrador del sistema.</span>");
				$mensaje->mostrar();
			}
		$object->setproperty('entidad', $id_entidad);
		$object->setproperty('tabla', $id_tabla);
		$object->setproperty('campo', $valores->{'campo'});
		$object->setproperty('desccampo', $valores->{'desccampo'});
		$object->setproperty('tipo', $valores->{'tipo'});
		
		if (($valores->{'longitud'} eq "") || ($valores->{'longitud'} eq "0"))
			{$object->setproperty('longitud', $Std::Config::maximoblob);}
		else
			{$object->setproperty('longitud', $valores->{'longitud'});}
			
		$object->setproperty('obligatorio', $valores->{'obligatorio'});
		$object->setproperty('tipocampo', $valores->{'tipocampo'});
		$object->setproperty('tablaref', $valores->{'tabla'});
		$object->setproperty('campoclaveref', $valores->{'campoclave'});
		$object->setproperty('campodescripcionref', $valores->{'campodescripcion'});
		$object->setproperty('valores', $valores->{'valores'});
	  }

	return $object;
}


sub getproperty{
	my $object= shift;
	my $property= shift;
	
	return $object->{$property};
}


sub setproperty{
	my $object= shift;
	my $property= shift;
	my $valor= shift;

	$object->{$property}=$valor;
	
	return $object->{$property};
}

sub esclave{
	my $object= shift;

	my $retorna;
	
	
	if ($object->{'tipocampo'} eq "C")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esdescripcion{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipocampo'} eq "D")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub espassword{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipo'} eq "P")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esfecha{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipo'} eq "D")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub escombo{
	my $object= shift;

	my $retorna;
	
	if (($object->{'tablaref'} ne "") || ($object->{'valores'} ne ""))
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}


sub esobligatorio{
	my $object= shift;

	my $retorna;
	
	if ($object->{'obligatorio'} eq "S")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esnumerico{
	my $object= shift;

	my $retorna;
	
	if (($object->{'tipo'} eq "N") || ($object->{'tipo'} eq "S") || ($object->{'tipo'} eq "F"))
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esmemohtml{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipo'} eq "H")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esmemo{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipo'} eq "M")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub traigodescripcion{
	my $object= shift;

	if ($object->{'tablaref'} ne "")
		{
		    my $queryaux  = "SELECT " . $object->getproperty('campodescripcionref');
		    $queryaux .= " FROM " . $object->getproperty('tablaref') . " ";
		    
		    if ($object->esnumerico())
		    	{$queryaux .= " WHERE " . $object->getproperty('campoclaveref') . " = " . $object->getproperty('valor');}
			else
		    	{$queryaux .= " WHERE " . $object->getproperty('campoclaveref') . " = '" . $object->getproperty('valor') . "'";}
			
			my $query = Std::Query->new($object->getproperty('CONEXION'));
		
			$query->queryrecord($queryaux);				
			my $valores = $query->getdatos();		
		
			return $valores->{$object->getproperty('campodescripcionref')};
		}
	else
		{
			my @pairs = split(/,/, $object->getproperty('valores'));
	
			foreach my $pair (@pairs) {
		        (my $codigo, my $desc) = split(/=/, $pair);
			
				if ($codigo eq $object->getproperty('valor'))
					{return $desc;}
			}
		}
}

sub armocombo{
	my $object = shift;
	my $name = shift;
	my $estilo = shift;
	my $valor = shift;
	my $tipoconsulta = shift;

	my $aceptablancos;
	my $combo;
	
	if ($object->{'tablaref'} ne "")
		{$combo = Std::ComboTabla->new($object->getproperty('CONEXION'),$name, $object->{'tablaref'} , $object->{'campoclaveref'}, $object->{'campodescripcionref'}, $valor,'','',$tipoconsulta,$estilo);}
	else
		{
			$combo = Std::ComboOpciones->new($name,$valor,$estilo,'','',$tipoconsulta); 

			my @pairs = split(/,/, $object->getproperty('valores'));
	
			foreach my $pair (@pairs) {
		        (my $codigo, my $desc) = split(/=/, $pair);
			
				$combo->addopcion($codigo, $desc);
			}
		}
		
	if ($object->esobligatorio() && !($tipoconsulta))
		{$aceptablancos="";}
	else
		{$aceptablancos="Y";}
		
	return $combo->gethtml($aceptablancos);
}

sub esserial{
	my $object= shift;

	my $retorna;
	
	
	if ($object->{'tipo'} eq "S")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub esemail{
	my $object= shift;

	my $retorna;
	
	if ($object->{'tipo'} eq "\@")
		{$retorna=1;}
	else
		{$retorna=0;}

	return $retorna;
}

sub siguienteserial{
	my $object= shift;

    my $queryaux  = "SELECT MAX(" . $object->getproperty('campo') . ") as maximo ";
    $queryaux .= " FROM " . $object->getproperty('tabla') . " ";

	my $query = Std::Query->new($object->getproperty('CONEXION'));

	$query->queryrecord($queryaux);				
	my $valores = $query->getdatos();		

	if (($valores->{'maximo'} eq "") || ($valores->{'maximo'} eq 0))
		{return 1;}
	else
		{return $valores->{'maximo'} + 1;}
}

sub gettipoavalidar{
	my $object= shift;

	my $retorna;

#			N - Numérico (Entero)
#			C - Cadena de Caracteres
#			E - Combo Armado (Enumeración)
#			D - Fecha 	(Sin implementar)
#			P - Password 
#			@ - Email
#			S - Serial
#			M - Memo Texto
#			H - Memo HTML
	
	if ($object->{'tipo'} eq "N")
		{$retorna='naturalcero';}
	elsif ($object->{'tipo'} eq "F")
		{$retorna='decimal';}
	elsif ($object->{'tipo'} eq "D")
		{$retorna='fecha';}
	elsif ($object->{'tipo'} eq "@")
		{$retorna='mail';}
	else
		{$retorna='texto';}

	return $retorna;
}

sub gethelper{
	my $object= shift;

	my $retorna="";

#			N - Numérico (Entero)
#			C - Cadena de Caracteres
#			E - Combo Armado (Enumeración)
#			D - Fecha 	(Sin implementar)
#			P - Password 
#			@ - Email
#			S - Serial
#			M - Memo Texto
#			H - Memo HTML
	
	if ($object->{'tipo'} eq "D")
		{$retorna='calendario';}

	return $retorna;
}

sub valido{
	my $object = shift;
	my $valor = shift;

	my $errores = 0;
	my $textoerrores = '';

	###
	### Valido campo obligatorio
	###
	if (($object->esobligatorio()) && ($valor eq "") && !($object->esserial()))
		{
		 $textoerrores.="- Debe completar el campo " . $object->getproperty('desccampo') . "<br>\n";
		 $errores=1;
		}

	###
	### Valido campo numérico (excepto seriales)
	###
	if (($object->esobligatorio()) && ($object->esnumerico() && !($object->esserial()) && !($valor =~ /^-?[0123456789,\.]+$/)))
		{
		 $textoerrores.="- El campo " . $object->getproperty('desccampo') . " debe ser numérico<br>\n";
		 $errores=1;
		}

	###
	### Valido longitud correcta (excepto seriales y combos)
	###
	my $longaux=length $valor;
	if (($object->getproperty('longitud') ne 0) && ($object->getproperty('longitud') ne "") && ($valor ne "") && !($object->escombo()) && !($object->esserial())) 
		{
		 if ($longaux > $object->getproperty('longitud'))
		   {
			 $textoerrores.="- El campo ". $object->getproperty('desccampo') . " no debe superar las " . $object->getproperty('longitud') . " posiciones<br>\n";
			 $errores=1;
		   }
		}

	###
	### Valido Email
	###
	if (($valor ne "") && $object->esemail() && !($valor =~ /\w+@\w+.\w+/))
		   {
			 $textoerrores.="- El campo " . $object->getproperty('desccampo') . " no tiene la estructura de un Email válido<br>\n";
			 $errores=1;
		   }
	
	### Agregar validaciones de tipos de dato...

	###
	### Valido Fecha
	###
	if (($valor ne "") && $object->esfecha())
		   {
			my $fecha = Std::Fecha->new($valor);
			if (!($fecha->esValida()))
				{
				 $textoerrores.="- El campo " . $object->getproperty('desccampo') . " no es una fecha válida<br>\n";
				 $errores=1;
				}			
		   }
	
	my @retorna=($errores, $textoerrores);
	
	return @retorna;
}

1;
