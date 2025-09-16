#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	ABM
# Ubicación:		Seg
# Descripción: 		Genera automáticamente ABMs sobre entidades
# Version:		1.00
# Fecha de Release:	17 de Mayo de 2006
# Autor:		Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Parámetros:	(Ninguno)
#				Retorna:	Referencia al Objeto.
#
#-----------------------------------------------------------------------------
package Seg::ABM;

use strict;

use CGI;
use Seg::Config;
use Seg::Mensaje;
use Seg::ABMCampos;
use Seg::Usuario;
use Seg::Permisos;
use CGI::Carp qw(fatalsToBrowser);
use Std::HTMLObject;
use Std::Fecha;

sub new {
	my $class	= shift;
	my $conexion = shift;
	my $usuario = shift;
	my $permisos = shift;
	my $id_entidad = shift;
	my $tipo = shift;
	
	my $object = {};

	bless $object, $class;
	
	$object->setproperty('CONEXION', $conexion);
	$object->setproperty('USUARIO', $usuario);
	$object->setproperty('PERMISOS', $permisos);
	$object->setproperty('TIPO', $tipo);

	if ($id_entidad ne "") 
	  {
		my $query = Std::Query->new($conexion);
		$query->queryrecord("SELECT * FROM seg_cababm WHERE id='$id_entidad'");		

		my $valores = $query->getdatos();		

		if ($valores->{'id'} eq "")
		  {
			my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
		
			$mensaje->setusuario($object->getproperty('USUARIO'));
			$mensaje->settitulo('Error: Entidad Inexistente');
			$mensaje->setcuerpo("<span class=\"titulonormalnegro\">La entidad no existe.<br>Contactese con el administrador del sistema.</span>");
			$mensaje->mostrar();
		  }

		$object->setproperty('id', $valores->{'id'});
		$object->setproperty('tabla', $valores->{'tabla'});
		$object->setproperty('desctabla', $valores->{'desctabla'});
		$object->setproperty('unidad', $valores->{'unidad'});
		$object->setproperty('tipo', $valores->{'tipo'});

		my $querycampos = Std::Query->new($conexion);
		$querycampos->querymultiple("SELECT * FROM seg_cababmcampos WHERE id = '$id_entidad' ORDER BY orden");	
		

  		my $arreglodetalle = $querycampos->getfilas();;
  		$object->setproperty('cantcampos', $querycampos->getcantfilas());

   		for (my $tindice=0; $tindice<$object->getproperty('cantcampos'); $tindice++)
		{
		  	my $indiceaux = $tindice+1;

			my $campo = Seg::ABMCampos->new($conexion,$id_entidad,$object->getproperty('tabla'),$arreglodetalle->[$tindice]{'campo'});
		  
			$object->setproperty($indiceaux, $campo);

			if ($campo->esclave())
				{
				
				 $object->setproperty('campoclave', $campo);
				 $Std::Config::debugging_digikol->ShowOnDebug('campoclave: ' . $object->getproperty('campoclave')  .  " <br>");
				 $object->setproperty('nrocampoclave', $indiceaux);
				}
			
			if ($campo->esdescripcion())
				{
				 $object->setproperty('campodescripcion', $campo);
				 $object->setproperty('nrocampodescripcion', $indiceaux);
				}
		}		
	  }

	if ($object->getproperty('cantcampos') eq 0)
	  {
		my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
	
		$mensaje->setusuario($object->getproperty('USUARIO'));
		$mensaje->settitulo('Error: Entidad sin Campos');
		$mensaje->setcuerpo("<span class=\"titulonormalnegro\">La entidad no tiene campos.<br>Contactese con el administrador del sistema.</span>");
		$mensaje->mostrar();
	  }

	if ($object->getproperty('campoclave') eq "")
	  {
		my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
	
		$mensaje->setusuario($object->getproperty('USUARIO'));
		$mensaje->settitulo('Error: sin Campo clave');
		$mensaje->setcuerpo("<span class=\"titulonormalnegro\">La entidad no tiene campo clave.<br>Contactese con el administrador del sistema.</span>");
		$mensaje->mostrar();
	  }
	  
	if ($object->getproperty('campodescripcion') eq "")
	  {
		my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
	
		$mensaje->setusuario($object->getproperty('USUARIO'));
		$mensaje->settitulo('Error: Sin Campo descripción');
		$mensaje->setcuerpo("<span class=\"titulonormalnegro\">La entidad no tiene campo descripcion.<br>Contactese con el administrador del sistema.</span>");
		$mensaje->mostrar();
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

sub espopup{
	my $object= shift;

	if ($object->{'TIPO'} eq "popup")
		{return 1}

	return 0;
}

sub espopupview{
	my $object= shift;

	if ($object->{'TIPO'} eq "popupview")
		{return 1}

	return 0;
}

sub procesoaccion {
	my $object= shift;
    my $actionargumento = shift;
    my $formulario = shift;
    my $valorclave = shift;
    my $tipoargumento = shift;

    if($object->espopupview()) {
		$actionargumento = 'consulta';
	}

    my $permisos = $object->getproperty('PERMISOS');

    SWITCH_ACCION: {
        if ($actionargumento =~ /^inicio$/) 
        		    {
        			$object->muestroformabm($actionargumento, $formulario);
        			last SWITCH_ACCION;
        		    }
        if ($actionargumento =~ /^opcion$/) 
        		    {
        			$object->muestroformabm($formulario->getfield('opcion'));
        			last SWITCH_ACCION;
        		    }
        if ($actionargumento =~ /^alta$|^modificacion$|^preconsulta$/) 
        		    {
					   	$object->muestroformabm($actionargumento,$formulario,$actionargumento,$valorclave);
	        			last SWITCH_ACCION;
        		    }
        if ($actionargumento =~ /^consulta$/) 
        		    {
					 	if (!$permisos->tienepermiso('consulta'))
					 		{
								my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
							
								$mensajepermisos->setusuario($object->getproperty('USUARIO'));
								$mensajepermisos->settitulo('Sin Permisos');
								$mensajepermisos->setcuerpo("<span class=\"titulonormalnegro\">Usted no tiene permisos para realizar esta acción.</span>");
								$mensajepermisos->mostrar();
					 		}
					 		
	        			$object->muestroentidad($valorclave);
	        			last SWITCH_ACCION;
        		    }
        if ($actionargumento =~ /^add$/) 
        		    {
					 if (!$permisos->tienepermiso('alta'))
					 		{
								my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
							
								$mensajepermisos->setusuario($object->getproperty('USUARIO'));
								$mensajepermisos->settitulo('Sin Permisos');
								$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
								$mensajepermisos->mostrar();
					 		}
					 		
					   (my $estatodook, my $mensajeerror)=$object->validaciones($actionargumento,$formulario);
					   	if ($estatodook eq "no")
				   			{$object->muestroformabm("correccion",$formulario,$actionargumento,$valorclave,$mensajeerror);}
				 	   	else
							{$object->procesoadd($formulario);}
						
						last SWITCH_ACCION;         			
        		    }
        if ($actionargumento =~ /^update$/) 
        		    {
					 	if (!$permisos->tienepermiso('modificacion'))
					 		{
								my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
							
								$mensajepermisos->setusuario($object->getproperty('USUARIO'));
								$mensajepermisos->settitulo('Sin Permisos');
								$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
								$mensajepermisos->mostrar();
					 		}
					   (my $estatodook, my $mensajeerror)=$object->validaciones($actionargumento,$formulario);

					   	if ($estatodook eq "no")
				   			{$object->muestroformabm("correccion",$formulario,$actionargumento,$valorclave,$mensajeerror);}
				 	   	else
							{$object->procesoupdate($formulario);}
						
						last SWITCH_ACCION;         			
        		    }
        if ($actionargumento =~ /^baja$/) 
        		    {
					 	if (!$permisos->tienepermiso('baja'))
					 		{
								my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
							
								$mensajepermisos->setusuario($object->getproperty('USUARIO'));
								$mensajepermisos->settitulo('Sin Permisos');
								$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
								$mensajepermisos->mostrar();
					 		}
						$object->procesobaja($valorclave);
						last SWITCH_ACCION;         			
        		    }
        if ($actionargumento =~ /^query$/) 
        		    {
					 	if (!$permisos->tienepermiso('consulta'))
					 		{
								my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
							
								$mensajepermisos->setusuario($object->getproperty('USUARIO'));
								$mensajepermisos->settitulo('Sin Permisos');
								$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
								$mensajepermisos->mostrar();
					 		}
					 		
					   (my $estatodook, my $mensajeerror, my $queryfinal)=$object->validacionesquery($actionargumento,$formulario);
						if ($estatodook eq "no")
					   		{$object->muestroformabm("preconsulta", $formulario, $actionargumento, $valorclave, $mensajeerror);}
					 	else
							{$object->muestroformabm("query",$formulario, $actionargumento, $valorclave, $mensajeerror, $queryfinal);}
					
						last SWITCH_ACCION;         			
        		    }
        if ($actionargumento =~ /^default$/) 
        		    {
						$object->muestropantallabase("<span class=\"titulonormalnegro\">Por favor, Seleccione una opcion para continuar</span>", $object->armobotonera("INICIAL"));
        				last SWITCH_ACCION;
        		    }
		else
			    {
						my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));

						$mensaje->setusuario($object->getproperty('USUARIO'));
						$mensaje->settitulo('Acción Inexistente');
						$mensaje->setcuerpo("La Acción recibida: $actionargumento no existe. Por favor, contáctese con el administrador del sistema");
						$mensaje->mostrar();
					
						exit 0;
			    }  
    }
	
    return 1;	
}

sub procesoupdate {
	my $object = shift;
	my $formulario = shift;

	my $valoresaux = "";
	
	for (my $tindice=1; $tindice<=$object->getproperty('cantcampos'); $tindice++)
		{
		  my $campo=$object->getproperty($tindice);
		  $valoresaux.= $campo->getproperty('campo') . "=";
		 
		    if ($campo->esnumerico())
		  	{
  	 		my $indform="campo" . $tindice;
		  	if ($formulario->getfield($indform) eq "")
  	 			{$valoresaux.='NULL';}
		  	 else
  	 			{$valoresaux.=$formulario->getfield($indform);}
  			}

		  elsif ($campo->esfecha())
		  	{
		  	 my $indform="campo" . $tindice;
			 my $fecha = Std::Fecha->new($formulario->getfield($indform));
			 $valoresaux.="'" . $fecha->getFecha('DB') . "'";
	  	   	 ### Modifica MMQ $valoresaux.="'" . $fecha->getFecha('DB') . "'";
		  	}
		  else
		  	{
	  		 if ($campo->espassword())
		  	   {
				  my $pwdencriptado= Std::Encripto->new($object->getproperty('CONEXION'));	
				  my $indform="campo" . $tindice;
				  my $valorencriptado= $pwdencriptado->setoriginal($formulario->getfield($indform));
		  	   	
		  	   	$valoresaux.="'" . $valorencriptado . "'";}
			 else
		  	   {
		  	   	my $indform="campo" . $tindice;
		  	   	$valoresaux.="'" . $formulario->getfield($indform) . "'";
		  	   }
		  		
			}
		  
		  if ($tindice ne $object->getproperty('cantcampos'))
		  	{$valoresaux.=", ";}
		}

		my $campoclave=$object->getproperty('campoclave');
		my $queryaux;
		
		if ($campoclave->esnumerico())
       		{
       		 my $indform="campo" . $object->getproperty('nrocampoclave');
       		 $queryaux="UPDATE ". $object->getproperty('tabla') . " SET $valoresaux WHERE " . $campoclave->getproperty('campo') . "=" . $formulario->getfield($indform);
       		}
		elsif ($campoclave->esfecha())
       		{
       		 my $indform="campo" . $object->getproperty('nrocampoclave');
			 my $fecha = Std::Fecha->new($formulario->getfield($indform));
       		 $queryaux="UPDATE ". $object->getproperty('tabla') . " SET $valoresaux WHERE " . $campoclave->getproperty('campo') . "=" . "'" . $fecha->getFecha('DB') . "'";
       		 ### Modifico MMQ -- $queryaux="UPDATE ". $object->getproperty('tabla') . " SET $valoresaux WHERE " . $campoclave->getproperty('campo') . "=" . "'" . $fecha->getFecha() . "'";
       		}
       	else
       		{
       		 my $indform="campo" . $object->getproperty('nrocampoclave');
       		 $queryaux="UPDATE ". $object->getproperty('tabla') . " SET $valoresaux WHERE " . $campoclave->getproperty('campo') . "= '" . $formulario->getfield($indform) . "'";
       	    }

	my $query = Std::Query->new($object->{'CONEXION'}); 
	$query->ejecuta($queryaux); 

	my $indform="campo" . $object->getproperty('nrocampoclave');
	$object->muestroentidad($formulario->getfield($indform));	
}

sub procesoadd {
	my $object = shift;
	my $formulario = shift;

	my $camposaux = "(";
	my $valoresaux = "(";

	for (my $tindice=1; $tindice<=$object->getproperty('cantcampos'); $tindice++)
		{
		  my $campoactual=$object->getproperty($tindice);
		  $camposaux.= $campoactual->getproperty('campo');

		  if ($campoactual->esserial())
		  	{
			  
		  	  my $nuevonumero = $campoactual->siguienteserial();
		  	  $valoresaux.=$nuevonumero;
		  	  
		  	  my $indform="campo" . $tindice;
		  	  $formulario->setfield($indform, $nuevonumero);
		  	}
		  elsif ($campoactual->esnumerico())
  			{
		  	 my $indform="campo" . $tindice;
  	 
		  	 if ($formulario->getfield($indform) eq "")
  	 			{$valoresaux.='NULL';}
  	 		 else
  	 			{$valoresaux.=$formulario->getfield($indform);}
  		  }

		  elsif ($campoactual->esfecha())
		  	{
		  	 my $indform="campo" . $tindice;
			 my $fecha = Std::Fecha->new($formulario->getfield($indform));
			 $valoresaux.="'" . $fecha->getFecha('DB') . "'";
	  	   	 ## Comenta MMQ por problemas de conversion datetime -- $valoresaux.="'" . $fecha->getFecha() . "'";
		  	}
		  else
		  	{
	  		 if ($campoactual->espassword())
		  	   {
				  my $pwdencriptado= Std::Encripto->new($object->getproperty('CONEXION'));	
				  my $indform="campo" . $tindice;				  
				  my $valorencriptado= $pwdencriptado->setoriginal($indform);
		  	   	
		  	   	$valoresaux.="'" . $valorencriptado . "'";}
			 else
		  	   {
		  	   	my $indform="campo" . $tindice;				  
		  	   	
		  	   	$valoresaux.="'" . $formulario->getfield($indform) . "'";}
		  	}
		  
		  if ($tindice eq $object->getproperty('cantcampos'))
		  	{
		  	 $camposaux.= ")";
		  	 $valoresaux.=")";
		  	}
		  else
		  	{
		  	 $camposaux.= ", ";
		  	 $valoresaux.=", ";
		  	}
		}

	my $queryaux = "INSERT INTO " . $object->getproperty('tabla') . " " . $camposaux . " VALUES " . $valoresaux;
    my $query = Std::Query->new($object->{'CONEXION'}); 
	$query->ejecuta($queryaux); 

	
	my $indform="campo" . $object->getproperty('nrocampoclave');
	

	$object->muestroentidad($formulario->getfield($indform));	
}

sub validaciones {
	my $object = shift;
	my $tipoaccion = shift;
	my $formulario = shift;

	my $estatodook="si";
	my $mensajeerror="";
	
	# VALIDO CAMPOS
	################
	for (my $tindice=1; $tindice<=$object->getproperty('cantcampos'); $tindice++)
		{
		 my $campoactual = $object->getproperty($tindice);
		 
		 my $indform="campo" . $tindice;				  
		 
		 (my $errores,my $textoerror)=$campoactual->valido($formulario->getfield($indform));
		 
		 if ($errores)
			{
			 $mensajeerror.=$textoerror;;
			 $estatodook="no";
			}
		}	
		
	if ($estatodook eq "no")
		{
		 my @retorno=($estatodook, $mensajeerror);
		 return @retorno;
		}
			
	# VALIDO SI LA ENTIDAD YA EXISTE (POR POTENCIALES REFRESH)
	################

	my $campoclave = $object->getproperty('campoclave');
	my $querysql;
	
	if (!($campoclave->esserial() && ($tipoaccion eq "add")))
		{
		if ($campoclave->esnumerico())
	       		{
	       		 my $indform="campo" . $object->getproperty('nrocampoclave');				  	
	       		 $querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "=" . $formulario->getfield($indform);	       		 
	       		}
		   elsif ($campoclave->esfecha())
	       		{
	       		 my $indform="campo" . $object->getproperty('nrocampoclave');
				 my $fecha = Std::Fecha->new($formulario->getfield($indform));
  	 			$querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha('DB')."'";
				## Comenta MMQ por error en la conversion de datetime --     $querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha()."'";
	       		}
	       	else
	       		{
				 my $indform="campo" . $object->getproperty('nrocampoclave');				  	
				 $querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $formulario->getfield($indform)."'";
				}

			my $query = Std::Query->new($object->getproperty('CONEXION'));
			$query->queryrecord($querysql);
	
			my $campoaux = $query->getdatos();		
			my $valoraux = $campoaux->{$campoclave->getproperty('campo')};
	
			if (($tipoaccion eq "add") && ($valoraux ne ""))
			  {
				 $mensajeerror.="- Ya existe un/a " . $object->getproperty('unidad') . ": " . $formulario->getfield($object->getproperty('nrocampoclave')) . "<br> No pudo ser incorporado</b><br>\n";
			 
				 $estatodook="no";
				 
				 my @retorno=($estatodook, $mensajeerror);
				 return @retorno;
			}
			
			if (($tipoaccion eq "update") && ($valoraux eq ""))
			  {
			  	 my $indform="campo" . $object->getproperty('nrocampoclave');				  	
			  	
				 $mensajeerror.="- No existe una Entidad " . $formulario->getfield($indform) . "<br> No pudo ser actualizado</b><br>\n";
			 
				 $estatodook="no";
				 
				 my @retorno=($estatodook, $mensajeerror);
				 return @retorno;
			}

		}
				
	 my @retorno=($estatodook, $mensajeerror);
	 return @retorno;
}

sub validacionesquery {
	my $object = shift;
	my $tipoaccion = shift;
	my $formulario = shift;
	
	my $listacampos="";
	my $where =" WHERE 1=1";
	
	my $estatodook="si";
	my $mensajeerror="";
	
	# VALIDO CAMPOS 
	################
	for (my $tindice=1; $tindice<=$object->getproperty('cantcampos'); $tindice++)
		{		 
		 my $campodesdeaux="campo" . $tindice . "-desde";
		 my $campohastaaux="campo" . $tindice . "-hasta";

		 my $valordesdeaux=$formulario->getfield($campodesdeaux);
		 my $valorhastaaux=$formulario->getfield($campohastaaux);
		 
		 my $campoactual = $object->getproperty($tindice);

		 
		 if ($campoactual->esfecha())
			{
			 my $aux_fecha = Std::Fecha->new();
			 $listacampos.=$aux_fecha->getSqlServerSelect($campoactual->getproperty('campo'), $campoactual->getproperty('campo'));
			}
		 else
		 	{$listacampos.=$campoactual->getproperty('campo');}
		 
		 if ($tindice != $object->getproperty('cantcampos'))
		 	{$listacampos.=", "}

		 if (($valordesdeaux ne "") || ($valorhastaaux ne ""))
			{
			 if ($campoactual->esnumerico())
			 	{
			 	 if (($valordesdeaux eq "") && ($valorhastaaux ne ""))
			 		{$valordesdeaux=0;}
			 	 if (($valorhastaaux eq "") && ($valordesdeaux ne ""))	
			 		{$valorhastaaux=99999999;}
			 	 if ($valordesdeaux > $valorhastaaux)	
					{
			 		 $mensajeerror.="- El campo " . $campoactual->getproperty('desccampo') . " desde no puede ser mayor al hasta.<br>\n";
			 		 $estatodook="no";
					}
				 $where .= " AND " . $campoactual->getproperty('campo') . " BETWEEN " . $valordesdeaux . " AND " . $valorhastaaux;				
				}
			 elsif ($campoactual->esfecha())
			 	{
			 	 if (($valordesdeaux eq "") && ($valorhastaaux ne ""))
			 		{$valordesdeaux='01-01-1900';}
			 	 if (($valorhastaaux eq "") && ($valordesdeaux ne ""))	
			 		{$valorhastaaux='01-01-2199';}

				 my $obj_fecha_desde = Std::Fecha->new($valordesdeaux);
				 if (!($obj_fecha_desde->esValida()))
				 	{
			 		 $mensajeerror.="- El campo " . $campoactual->getproperty('desccampo') . " no es una fecha válida.<br>\n";
			 		 $estatodook="no";
				 	}
				 my $obj_fecha_hasta = Std::Fecha->new($valorhastaaux);
				 if (!($obj_fecha_hasta->esValida()))
				 	{
			 		 $mensajeerror.="- El campo " . $campoactual->getproperty('desccampo') . " no es una fecha válida.<br>\n";
			 		 $estatodook="no";
				 	}

			 	 if ($obj_fecha_hasta->compara($obj_fecha_desde, '<'))
					{
			 		 $mensajeerror.="- El campo " . $campoactual->getproperty('desccampo') . " desde no puede ser mayor al hasta.<br>\n";
			 		 $estatodook="no";
					}

				 $where .= " AND " . $campoactual->getproperty('campo') . " BETWEEN '" . $obj_fecha_desde->getFecha('DB') . "' AND '" . $obj_fecha_hasta->getFecha('DB') . "'";
				 ## Modifico MMQ -- $where .= " AND " . $campoactual->getproperty('campo') . " BETWEEN '" . $obj_fecha_desde->getFecha() . "' AND '" . $obj_fecha_hasta->getFecha() . "'";
				}
			else
			 	{
			 	 if (($valordesdeaux eq "") && ($valorhastaaux ne ""))
			 		{$valordesdeaux='AAAA';}
			 	 if (($valorhastaaux eq "") && ($valordesdeaux ne ""))	
			 		{$valorhastaaux='zzzz';}
			 	 if ($valordesdeaux gt $valorhastaaux)	
					{
			 		 $mensajeerror.="- El campo " . $campoactual->getproperty('desccampo') . " desde no puede ser mayor al hasta.<br>\n";
			 		 $estatodook="no";
					}
				 $where .= " AND " . $campoactual->getproperty('campo') . " BETWEEN '" . $valordesdeaux . "' AND '" . $valorhastaaux . "'";
				}
			}

		}

	my $order="";
	if ($formulario->getfield('orden') ne "")
		{$order=" ORDER BY " . $formulario->getfield('orden');}
	else
		{
	 	 my $campodescripcion=$object->getproperty('campodescripcion');
		 my $cod_campodesc=$campodescripcion->getproperty('campo');
		 $order=" ORDER BY " . $cod_campodesc;
		}
	
	my $queryfinal="SELECT " . $listacampos . " FROM " . $object->getproperty('tabla') . "$where" . "$order" ;

	my @retorno=($estatodook, $mensajeerror, $queryfinal);
	return @retorno;
}

sub procesobaja {
	my $object = shift;
	my $valorclave = shift;
		
	my $campoclave = $object->getproperty('campoclave');
	my $querysql;
	
	if ($campoclave->esnumerico())
       		{$querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "=" . $valorclave;}
  	elsif  ($campoclave->esfecha())
       		{
			 my $fecha = Std::Fecha->new($valorclave);	  	   	 
       		 $querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha('DB') . "'";
		 	## Modifica MMQ $querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha() . "'";
       		}
  	else
       		{$querysql="SELECT " . $campoclave->getproperty('campo') . " FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $valorclave . "'";}

	my $query = Std::Query->new($object->getproperty('CONEXION'));
	$query->queryrecord($querysql);
	
	my $campoaux = $query->getdatos();		

	if ($campoaux eq "")
		{
			my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));

			$mensaje->setusuario($object->getproperty('USUARIO'));
			$mensaje->settitulo('Se ha producido un Error');
			$mensaje->setcuerpo("$valorclave no existe en " . $object->getproperty('desctabla'));
			$mensaje->mostrar();
		
			exit 0;
		}	
  	  	
	# BORRO EL REGISTRO DE LA TABLA
	################

	my $querybaja;
	if ($campoclave->esnumerico())
       		{$querybaja="DELETE FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "=" . $valorclave;}
  	elsif  ($campoclave->esfecha())
       		{
			 my $fecha = Std::Fecha->new($valorclave);	  	   	 
			 $querybaja="DELETE FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha('DB') . "'";
			 ## Modifico MMQ -- $querybaja="DELETE FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha() . "'";
       		}
  	else
       		{$querybaja="DELETE FROM " . $object->getproperty('tabla') . " WHERE " . $campoclave->getproperty('campo') . "='" . $valorclave . "'";}

	
	my $querydelete = Std::Query->new($object->{'CONEXION'}); 
	$querydelete->ejecuta($querybaja); 
	
	$object->muestropantallabase("<span class=\"titulonormalnegro\">$valorclave fue eliminado exitosamente de " . $object->getproperty('desctabla'). "<br><br>Por favor, Seleccione una opcion para continuar</span>", $object->armobotonera("INICIAL"));
}

sub muestroformabm {
	my $object = shift;
	my $tipoaccion = shift;
	my $formulario = shift;
	my $proxaccion = shift;
	my $valorclave = shift;
	my $mensajeerror = shift;
	my $queryfinal = shift;

	my $nuevaaccion;
	my $txtboton;

    my $permisos = $object->getproperty('PERMISOS');

    SWITCH_INICIALIZO_VALORES: {
		if ($tipoaccion eq "inicio")
			 {
				$nuevaaccion="opcion";
				$txtboton=$object->armoboton("Seleccionar");
				
				last SWITCH_INICIALIZO_VALORES;			
		     }
		if ($tipoaccion eq "query")
			 {
			 	if (!$permisos->tienepermiso('consulta'))
			 		{
						my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
					
						$mensajepermisos->setusuario($object->getproperty('USUARIO'));
						$mensajepermisos->settitulo('Sin Permisos');
						$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
						$mensajepermisos->mostrar();
			 		}
			 		
			 	$nuevaaccion="opcion";
				$txtboton.=$object->armoboton("Volver", 'BACK');
				
				last SWITCH_INICIALIZO_VALORES;			
		     }
		if ($tipoaccion eq "correccion")
			 {
				for (my $tindice=1; $tindice <= $object->getproperty('cantcampos'); $tindice++)
					{
					 my $campoactual=$object->getproperty($tindice);
					 
					 my $indform="campo" . $tindice;				  	
					 
					 $campoactual->setproperty('valor',$formulario->getfield($indform));
					}
				
				 $nuevaaccion=$proxaccion;
				 $txtboton=$object->armoboton("Actualizar");
				 $txtboton.=" " . $object->armoboton("Volver", 'BACK');
				
				 last SWITCH_INICIALIZO_VALORES;
		   } 
		if ($tipoaccion eq "alta")
			    {
			 	if (!$permisos->tienepermiso('alta'))
			 		{
						my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
					
						$mensajepermisos->setusuario($object->getproperty('USUARIO'));
						$mensajepermisos->settitulo('Sin Permisos');
						$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
						$mensajepermisos->mostrar();
			 		}
			 		
				for (my $tindice=1; $tindice <= $object->getproperty('cantcampos'); $tindice++)
					{
					 my $campoactual=$object->getproperty($tindice);
					 $campoactual->setproperty('valor',"");
					}
				
				if ($object->getproperty('tipo') eq "N")
				   {
					$nuevaaccion="add";
					$txtboton=$object->armoboton("Agregar");
					$txtboton.=" " . $object->armoboton("Volver", 'BACK');
					
					last SWITCH_INICIALIZO_VALORES;
				   }
				#elsif ($ENTIDAD->{'tipo'} eq "D")
				#   {
				#	$nuevaaccion="altadetalle";
				#	$txtboton=&gen_armoboton("Pasar a $ENTIDAD->{'detalle'}->{'desctabla'}");
				#   }
				else
				   {
					my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
				
					$mensaje->setusuario($object->getproperty('USUARIO'));
					$mensaje->settitulo('Tipo de Entidad Inexistente');
					$mensaje->setcuerpo("Tipo de Entidad: " . $object->getproperty('tipo') . " Inexistente. Por favor, contáctese con el administrador del sistema");
					$mensaje->mostrar();
				
					exit 0;
				   
					last SWITCH_INICIALIZO_VALORES;
			     }
			 }
		if ($tipoaccion eq "modificacion")
			     {
			 	if (!$permisos->tienepermiso('modificacion'))
			 		{
						my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
					
						$mensajepermisos->setusuario($object->getproperty('USUARIO'));
						$mensajepermisos->settitulo('Sin Permisos');
						$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
						$mensajepermisos->mostrar();
			 		}
			 		
				  $object->asignovaloresentidad($valorclave, "modificacion");

				  my $campoactual=$object->getproperty('campoclave');
		
				  if ($campoactual->getproperty('campo') eq "")
					   {
					   	
						my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
					
						$mensaje->setusuario($object->getproperty('USUARIO'));
						$mensaje->settitulo('Entidad Inexistente');
						$mensaje->setcuerpo("El " . $object->getproperty('unidad') . " recibido: $valorclave no existe.");
						$mensaje->mostrar();
					
						exit 0;
					   	
						return 1;
					   }	
				
				if ($object->getproperty('tipo') eq "N")
				   {
					$nuevaaccion="update";
					$txtboton=$object->armoboton("Actualizar");
				    $txtboton.=" " . $object->armoboton("Volver", 'BACK');

					last SWITCH_INICIALIZO_VALORES;
				   }
				#elsif ($ENTIDAD->{'tipo'} eq "D")
				#   {
				#	$nuevaaccion="updatedetalle";
				#	$txtboton=&gen_armoboton("Pasar a Detalle");
				#   }
				else
				   {
					my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
				
					$mensaje->setusuario($object->getproperty('USUARIO'));
					$mensaje->settitulo('Tipo de Entidad Inexistente');
					$mensaje->setcuerpo("Tipo de Entidad: " . $object->getproperty('tipo') . " Inexistente. Por favor, contáctese con el administrador del sistema");
					$mensaje->mostrar();
				
					exit 0;
				   
					last SWITCH_INICIALIZO_VALORES;
			     }
			 }
		if ($tipoaccion eq "preconsulta")
			     {
			 	  if (!$permisos->tienepermiso('consulta'))
			 		{
						my $mensajepermisos = Seg::Mensaje->new($object->getproperty('CONEXION'));
					
						$mensajepermisos->setusuario($object->getproperty('USUARIO'));
						$mensajepermisos->settitulo('Sin Permisos');
						$mensajepermisos->setcuerpo("Usted no tiene permisos para realizar esta acción.");
						$mensajepermisos->mostrar();
			 		}
			 		
			    	if ($proxaccion eq "query")
			    		{
						 for (my $tindice=1; $tindice <= $object->getproperty('cantcampos'); $tindice++)
						   {
						 	my $campodesdeaux="campo" . $tindice . "-desde";
					 		my $campohastaaux="campo" . $tindice . "-hasta";
			
							my $campoactual=$object->getproperty($tindice);
							my $auxidesde=$campoactual->getproperty('campo') . "-desde";
							my $auxihasta=$campoactual->getproperty('campo') . "-hasta";
	
						 	$campoactual->setproperty('valor-desde',$formulario->getfield($campodesdeaux));
						 	$campoactual->setproperty('valor-hasta',$formulario->getfield($campohastaaux));
					 	   }
						}
					else
						{
						 for (my $tindice=1; $tindice <= $object->getproperty('cantcampos'); $tindice++)
						   {
							my $campoactual=$object->getproperty($tindice);
							
						 	$campoactual->setproperty('valor-desde',"");
						 	$campoactual->setproperty('valor-hasta',"");
					 	   }
						}
				
					$nuevaaccion="query";
					$txtboton=$object->armoboton("Consultar");
					$txtboton.=" " . $object->armoboton("Volver", 'BACK');
					
					last SWITCH_INICIALIZO_VALORES;
			    }
	
		my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
	
		$mensaje->setusuario($object->getproperty('USUARIO'));
		$mensaje->settitulo('Acción Inexistente');
		$mensaje->setcuerpo("La acción recibida: " . $tipoaccion . " no existe. Por favor, contáctese con el administrador del sistema");
		$mensaje->mostrar();
	
		exit 0;
	}

	my $templateform = Std::Template->new();	
	$templateform->setruta($Seg::Config::formabmgenerico);
	$templateform->setheaderhtml(0);
	
	my $pantallaform;
	
	my $actionaux=$Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=" . $nuevaaccion;

	my $validaciones="";
	
	$pantallaform->{'mensaje_error'}  = $mensajeerror;
	$pantallaform->{'id'} 	= $object->getproperty('id');
	$pantallaform->{'texto_boton'} 	= $txtboton;
	($pantallaform->{'detalle_campos'}, $pantallaform->{'validaciones'}) 	= $object->preparodetallecampos($tipoaccion, $queryfinal, $proxaccion);
	$pantallaform->{'action_form'} = $actionaux;
		
	$templateform->setcampos($pantallaform);
	
	$object->muestropantallabase($templateform->parsear(),$object->armobotonera("INICIAL"));
	
	return 1;
}

sub preparodetallecampos{
	my $object = shift;
	my $tipoaccion = shift;
	my $queryfinal = shift;
	my $proxaccion = shift;

    my $txtdetallecampos="";
    my $validaciones="";

	#$txtdetallecampos.="<input type=\"hidden\" name=\"entidad\" value=\"" . $object->getproperty('id') . "\">\n";
	$txtdetallecampos.="<table width=\"95%\" border=\"0\" cellpadding=\"2\" align=\"center\" cellspacing=\"0\">\n";

    SWITCH_DETALLE_ACCION: {
        if ($tipoaccion eq "inicio") 
	    {
	     	$txtdetallecampos.=$object->preparodetalleinicio();
			last SWITCH_DETALLE_ACCION;
	    }
        if ($tipoaccion eq "query") 
	    {
			$txtdetallecampos.="<tr><td>\n";

	    	$txtdetallecampos.=$object->preparodetallequery($queryfinal);		

			$txtdetallecampos.="</td></tr>\n";

			last SWITCH_DETALLE_ACCION;
	    }        		    
       		    

	#
	#===== Proceso detalle de campos de cabecera ====
	#
	
	for (my $tindice=1; $tindice<=$object->getproperty('cantcampos'); $tindice++)
		{
		  my $campoactual=$object->getproperty($tindice);

		  my $asterisco;
		  my $sizeaux;
		  my $maxchars;
		  my $enter;
		  
		  if (!(($campoactual->esmemo() || $campoactual->esmemohtml())) || ($tipoaccion ne "preconsulta"))
		  		### Si el campo es memo o memo html y es preconsulta => Salteo el campo
		    {
			  if (($campoactual->esobligatorio()) && ($tipoaccion ne "preconsulta") && ($tipoaccion ne "consulta"))
			  	{$asterisco="<span class=\"asterisco\">(*)</span>";}
			  else
				{$asterisco="";}
	
			  $txtdetallecampos.="<tr><td width=\"205\" align=\"left\"><span class=\"textonormalnegrobold\">";
			  
			  $txtdetallecampos.=$campoactual->getproperty('desccampo') . " " . $asterisco . ":";
	
			  $txtdetallecampos.="</span></td>\n";
			  
			  $txtdetallecampos.="<td width=\"506\" align=\"left\"><span class=\"textonormalnegro\">\n";
	
			 if ($campoactual->esnumerico())
			   	{
			   	 $sizeaux=10;
			   	 $enter="";
			   	}
			 elsif ($campoactual->getproperty('longitud') < 10) 
			 	{
				 	$sizeaux=10;
				 	$enter="";
				 	$maxchars=10;
			 	}
			 elsif ($campoactual->getproperty('longitud') < 20) 
			 	{
				 	 $sizeaux=20;
				 	 $enter="";
				 	 $maxchars=$campoactual->getproperty('longitud');
			 	}
			 else
			 	{
				 	$sizeaux=60;
				 	$enter="<br>";
				 	$maxchars=$campoactual->getproperty('longitud');
			 	}
				
			  if ((($tipoaccion eq "modificacion") || ($proxaccion eq "update")) && ($campoactual->esclave()))
			  	{
			  	 $txtdetallecampos.=$campoactual->getproperty('valor');
			  	 
			  	 #$txtdetallecampos.="<input type=\"hidden\" name=\"campo$tindice\" value=\"" . $campoactual->getproperty('valor') . "\">";
				 my $campoaux = Std::HTMLObject->new();	
				 $campoaux->setproperty('tipo','hidden');
				 $campoaux->setproperty('name','campo' . $tindice);
				 $campoaux->setproperty('value',$campoactual->getproperty('valor'));
				 if ($campoactual->esobligatorio())
				 	{$campoaux->setproperty('nulos','N');}
				 else
				 	{$campoaux->setproperty('nulos','S');}
				 $txtdetallecampos.= $campoaux->gethtml();
				 $validaciones.= $campoaux->getvalidacionsubmit();
				}
			  elsif ((($tipoaccion eq "alta") || (($tipoaccion eq "correccion") && ($proxaccion ne "update"))) && ($campoactual->esserial()))
			  	{$txtdetallecampos.="Asignación Automática";}
			  elsif ($tipoaccion eq "consulta")
			  	{
				 if ($campoactual->escombo())
				  	 {$txtdetallecampos.=$campoactual->traigodescripcion();}
				 else
				  	 {
					 if ($campoactual->espassword())
					   {$txtdetallecampos.= "*****";}
					 else
					   {$txtdetallecampos.=$campoactual->getproperty('valor');}
				  	 }
			  	}
			  elsif ($tipoaccion eq "preconsulta")
			  	{		  
		  		 my $auxidesde=$campoactual->getproperty('campo') . "-desde";
				 my $auxihasta=$campoactual->getproperty('campo') . "-hasta";
	
				 if ($campoactual->escombo())
				 	{
				  	 $txtdetallecampos.="<table><tr><td><span class=\"textonormalnegrobold\">Desde </span></td><td>" . $campoactual->armocombo("campo$tindice-desde",'campodetextoform', $campoactual->getproperty('valor'),1) . "</td></tr>";
				  	 $txtdetallecampos.="<tr><td><span class=\"textonormalnegrobold\">Hasta </span></td><td>" . $campoactual->armocombo("campo$tindice-hasta",'campodetextoform', $campoactual->getproperty('valor'),1) . "</td></tr>";
				  	 $txtdetallecampos.="</table><br>";
				 	}
				 else
				 	{
				  	 $txtdetallecampos.="<table><tr><td><span class=\"textonormalnegrobold\">Desde </span></td><td>\n";				  	 				  	 
				  	 #$txtdetallecampos.="  <input type=\"text\" size=\"$sizeaux\" name=\"campo$tindice-desde\" maxlength=\"$maxchars\" value=\"" . $campoactual->getproperty('valordesde') . "\" class=\"campodetextoform\">";
				  	 
					 my $campoaux = Std::HTMLObject->new();	
					 $campoaux->setproperty('tipo','text');
					 $campoaux->setproperty('name','campo' . $tindice . '-desde');
				 	 $campoaux->setproperty('value',$campoactual->getproperty('valordesde'));
					 
					 my $atributos=undef;
					 $atributos->{'size'}		=$sizeaux;
					 $atributos->{'maxlength'}	=$maxchars;
					 $campoaux->setproperty('atributos',$atributos);

					 $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					 $campoaux->setproperty('helper',$campoactual->gethelper());
					 $campoaux->setproperty('nulos','S');
					 $txtdetallecampos.= $campoaux->gethtml();
					 $validaciones.= $campoaux->getvalidacionsubmit();
				  	 				  	 
				  	 $txtdetallecampos.="</td></tr><tr><td><span class=\"textonormalnegrobold\">Hasta </span></td><td>\n";
				  	 #$txtdetallecampos.="<input type=\"text\" size=\"$sizeaux\" name=\"campo$tindice-hasta\" maxlength=\"$maxchars\" value=\"" . $campoactual->getproperty('valorhasta') . "\" class=\"campodetextoform\">";

					 my $campoaux = Std::HTMLObject->new();	
					 $campoaux->setproperty('tipo','text');
					 $campoaux->setproperty('name','campo' . $tindice . '-hasta');
				 	 $campoaux->setproperty('value',$campoactual->getproperty('valorhasta'));

					 my $atributos=undef;
					 $atributos->{'size'}		=$sizeaux;
					 $atributos->{'maxlength'}	=$maxchars;
					 $campoaux->setproperty('atributos',$atributos);

					 $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					 $campoaux->setproperty('helper',$campoactual->gethelper());
					 $campoaux->setproperty('nulos','S');
					 $txtdetallecampos.= $campoaux->gethtml();
					 $validaciones.= $campoaux->getvalidacionsubmit();
					 
				  	 $txtdetallecampos.="</td></tr></table><br>";
				 	}
			  	}		  	
			  else
			  	{		  
				 if ($campoactual->escombo())
				   	{
				   		my $indform="campo" . $tindice;
				   		$txtdetallecampos.=$campoactual->armocombo($indform,'campodetextoform', $campoactual->getproperty('valor'));}
				 else
				  	 {
				  	  if ($campoactual->espassword())
				  	  	{
						  my $pwdencriptado= Std::Encripto->new($object->getproperty('CONEXION'));	
						  my $valorenclaro= $pwdencriptado->setencriptado($campoactual->getproperty('valor'));
				  	  	 
					 	  my $campoaux = Std::HTMLObject->new();	
						  $campoaux->setproperty('tipo','password');
						  $campoaux->setproperty('name','campo' . $tindice);
					 	  $campoaux->setproperty('value',$valorenclaro);

						  my $atributos=undef;
						  $atributos->{'size'}		=$sizeaux;
						  $atributos->{'maxlength'}	=$maxchars;
						  $campoaux->setproperty('atributos',$atributos);
						  #$campoaux->setproperty('validacion','texto');
						  if ($campoactual->esobligatorio())
						 	{$campoaux->setproperty('nulos','N');}
						  else
						 	{$campoaux->setproperty('nulos','S');}
					      $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					      $campoaux->setproperty('helper',$campoactual->gethelper());
						  $txtdetallecampos.= $campoaux->gethtml();
						  $validaciones.= $campoaux->getvalidacionsubmit();
				  	  	}
					  elsif  ($campoactual->esmemo())
				  	  	{
				  	  	  #$txtdetallecampos.="<textarea name=\"campo$tindice\" cols=\"$sizeaux\" rows=\"10\" class=\"campodetextoform\">" . $campoactual->getproperty('valor') . "</textarea>\n";
				  	  	  my $campoaux = Std::HTMLObject->new();	
						  $campoaux->setproperty('tipo','textarea');
						  $campoaux->setproperty('name','campo' . $tindice);
					 	  $campoaux->setproperty('content',$campoactual->getproperty('valor'));

						  my $atributos=undef;
						  $atributos->{'cols'}		=$sizeaux;
						  $atributos->{'rows'}		='10';
						  $atributos->{'maxlength'}	=$maxchars;
						  $campoaux->setproperty('atributos',$atributos);
						  #$campoaux->setproperty('validacion','texto');
						  if ($campoactual->esobligatorio())
						 	{$campoaux->setproperty('nulos','N');}
						  else
						 	{$campoaux->setproperty('nulos','S');}
					      $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					      $campoaux->setproperty('helper',$campoactual->gethelper());
						  $txtdetallecampos.= $campoaux->gethtml();
						  $validaciones.= $campoaux->getvalidacionsubmit();
						}
					  elsif  ($campoactual->esmemohtml())
				  	  	{
				  	  	  #$txtdetallecampos.="<textarea name=\"campo$tindice\" cols=\"$sizeaux\" rows=\"10\" class=\"campodetextoform\">" . $campoactual->getproperty('valor') . "</textarea>\n";
				  	  	  #$txtdetallecampos.="<script language=javascript1.2>editor_generate('campo$tindice')</script>\n";				  	  	  
				  	  	  my $campoaux = Std::HTMLObject->new();	
						  $campoaux->setproperty('tipo','textareahtml');
						  $campoaux->setproperty('name','campo' . $tindice);
					 	  $campoaux->setproperty('content',$campoactual->getproperty('valor'));

						  my $atributos=undef;
						  $atributos->{'cols'}		=$sizeaux;
						  $atributos->{'rows'}		='10';
						  $atributos->{'maxlength'}	=$maxchars;
						  $campoaux->setproperty('atributos',$atributos);

						  #$campoaux->setproperty('validacion','texto');
						  if ($campoactual->esobligatorio())
						 	{$campoaux->setproperty('nulos','N');}
						  else
						 	{$campoaux->setproperty('nulos','S');}
					      $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					      $campoaux->setproperty('helper',$campoactual->gethelper());
						  $txtdetallecampos.= $campoaux->gethtml();
						  $validaciones.= $campoaux->getvalidacionsubmit();
				  	  	}
					  else
				  	  	{
				  	  	 #$txtdetallecampos.="<input type=\"text\" size=\"$sizeaux\" name=\"campo$tindice\" maxlength=\"$maxchars\" value=\"" . $campoactual->getproperty('valor') . "\" class=\"campodetextoform\">";
						 my $campoaux = Std::HTMLObject->new();	
						 $campoaux->setproperty('tipo','text');
						 $campoaux->setproperty('name','campo' . $tindice);
					 	 $campoaux->setproperty('value',$campoactual->getproperty('valor'));

						 my $atributos=undef;
						 $atributos->{'size'}		=$sizeaux;
						 $atributos->{'maxlength'}	=$maxchars;
						 $campoaux->setproperty('atributos',$atributos);
						 #$campoaux->setproperty('validacion','texto');
						 if ($campoactual->esobligatorio())
						 	{$campoaux->setproperty('nulos','N');}
						 else
						 	{$campoaux->setproperty('nulos','S');}
					     $campoaux->setproperty('validacion',$campoactual->gettipoavalidar());
					     $campoaux->setproperty('helper',$campoactual->gethelper());
						 $txtdetallecampos.= $campoaux->gethtml();
						 $validaciones.= $campoaux->getvalidacionsubmit();
				  	  	}
				  	 }
			  	}		  	
			  
			  $txtdetallecampos.="</span></td></tr>\n";
		    }
    	}

	 if ($tipoaccion eq "preconsulta")
	 	{
		  $txtdetallecampos.="<tr><td width=\"205\" align=\"left\"><span class=\"textonormalnegrobold\">";
		  $txtdetallecampos.="Ordenar por:";
		  $txtdetallecampos.="</span></td>\n";
		  
	 	  my $campoclave=$object->getproperty('campoclave');
		  my $cod_campoclave=$campoclave->getproperty('campo');
		  my $desc_campoclave=$campoclave->getproperty('desccampo');

	 	  my $campodescripcion=$object->getproperty('campodescripcion');
		  my $cod_campodesc=$campodescripcion->getproperty('campo');
		  my $desc_campodesc=$campodescripcion->getproperty('desccampo');
		  
		  $txtdetallecampos.="<td width=\"506\" align=\"left\"><span class=\"textonormalnegro\">\n";
  		  #$txtdetallecampos.="<input name=\"orden\" type=\"radio\" value=\"$cod_campodesc\" class=\"optionbuttonform\" checked>\n";
		  my $campoaux = Std::HTMLObject->new();	
		  $campoaux->setproperty('tipo','radio');
		  $campoaux->setproperty('name','orden');
	 	  $campoaux->setproperty('value',$cod_campodesc);
	 	  $campoaux->setproperty('checked',1);
		  $campoaux->setproperty('atributos','');
		  #$campoaux->setproperty('validacion','texto');
		  $campoaux->setproperty('nulos','S');
		  $txtdetallecampos.= $campoaux->gethtml();
		  $validaciones.= $campoaux->getvalidacionsubmit();

  		  $txtdetallecampos.=" $desc_campodesc<br>\n";

  		  #$txtdetallecampos.="<input name=\"orden\" type=\"radio\" value=\"$cod_campoclave\" class=\"optionbuttonform\">\n";
		  my $campoaux = Std::HTMLObject->new();	
		  $campoaux->setproperty('tipo','radio');
		  $campoaux->setproperty('name','orden');
	 	  $campoaux->setproperty('value',$cod_campoclave);
	 	  $campoaux->setproperty('checked',0);
		  $campoaux->setproperty('atributos','');
		  #$campoaux->setproperty('validacion','texto');
		  $campoaux->setproperty('nulos','S');
		  $txtdetallecampos.= $campoaux->gethtml();
		  $validaciones.= $campoaux->getvalidacionsubmit();

  		  $txtdetallecampos.=" $desc_campoclave\n";
	  	  $txtdetallecampos.="</span></td></tr>\n";
	   }
    }
	
	$txtdetallecampos.="</table>\n";

	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','text');
	
    return ($txtdetallecampos, $campoaux->IncluyoValidaciones($validaciones,'SUBMIT'));
}

	
sub preparodetalleinicio{
	my $object = shift;
		
	my $txtdetallecampos="";
	
 	$txtdetallecampos.="<input type=\"hidden\" name=\"entidad\" value=\"" . $object->getproperty('id') . "\">\n";
 	$txtdetallecampos.="<table width=\"70%\" border=\"0\" cellspacing=\"0\" cellpadding=\"5\">\n";
 	$txtdetallecampos.="                          <tr> \n";
 	$txtdetallecampos.="                            <td width=\"23%\"> \n";
 	$txtdetallecampos.="                              <div align=\"right\"> \n";
 	$txtdetallecampos.="                                <input type=\"radio\" name=\"opcion\" value=\"alta\" checked>\n";
 	$txtdetallecampos.="                              </div>\n";
 	$txtdetallecampos.="                            </td>\n";
 	$txtdetallecampos.="                            <td width=\"77%\"><font size=\"2\" face=\"Verdana, Arial, Helvetica, sans-serif\">Agregar " . $object->getpropery('unidad') . "</font></td>\n";
 	$txtdetallecampos.="                          </tr>\n";
 	$txtdetallecampos.="                          <tr> \n";
 	$txtdetallecampos.="                            <td width=\"23%\"> \n";
 	$txtdetallecampos.="                              <div align=\"right\"> \n";
 	$txtdetallecampos.="                                <input type=\"radio\" name=\"opcion\" value=\"preconsulta\">\n";
	$txtdetallecampos.="                              </div>\n";
 	$txtdetallecampos.="                            </td>\n";
 	$txtdetallecampos.="                            <td width=\"77%\"><font size=\"2\" face=\"Verdana, Arial, Helvetica, sans-serif\">Consultar " . $object->getpropery('unidad') . "</font></td>\n";
 	$txtdetallecampos.="                          </tr>\n";
 	$txtdetallecampos.="                        </table>\n";

    return $txtdetallecampos;
}

sub preparodetallequery{
	my $object = shift;
	my $queryfinal = shift;
		
	my $txtdetallecampos="";
	
	# Pido los permisos para mostrar los botones grisados o no
	my $permisos = $object->getproperty('PERMISOS');
	
	my $queryentidades = Std::Query->new($object->getproperty('CONEXION'));
	$queryentidades->querymultiple($queryfinal);

	my $arreglodeentidades = $queryentidades->getfilas();;

     my $fondo;

	for (my $tindice=0; $tindice<$queryentidades->getcantfilas(); $tindice++)
		{
		  my $campoclave=$object->getproperty('campoclave');
		  my $nombrecampoclave=$campoclave->getproperty('campo');

		  my $campodescripcion=$object->getproperty('campodescripcion');
		  my $nombrecampodescripcion=$campodescripcion->getproperty('campo');
		  
		  if ($arreglodeentidades->[$tindice]{$nombrecampoclave} eq "")
			{next;}
		 
		 my $textocampo="";
		 
		 $textocampo.= "<span class=\"textonormalnegro\"> " . $campoclave->getproperty('desccampo') . ": <span><span class=\"textonormalnegrobold\"> " . $arreglodeentidades->[$tindice]{$nombrecampoclave} . "</span><br>\n";
		 $textocampo.= "<span class=\"textonormalnegro\"> " . $campodescripcion->getproperty('desccampo') . ": <span><span class=\"textonormalnegrobold\"> " . $arreglodeentidades->[$tindice]{$nombrecampodescripcion}. "</span><br>\n";

		 if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
         else
              {$fondo = "#DDDDDD";}

		 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"$fondo\">\n";
		 $txtdetallecampos.="        <tr> \n";
		 $txtdetallecampos.="          <td width=\"82%\" height=\"29\" align=\"left\">$textocampo</td>\n";
		 $txtdetallecampos.="          <td width=\"14%\" height=\"29\"><div align=\"right\">\n";
		 $txtdetallecampos.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $txtdetallecampos.="            <tr>\n";		 

	 	 if($object->espopup()) {
			 $txtdetallecampos.="              <td><a href=\"javascript:SeleccionoDelHelp('" . $arreglodeentidades->[$tindice]{$nombrecampoclave} . "','" . $arreglodeentidades->[$tindice]{$nombrecampodescripcion} . "')\"><img src=\"" . $Seg::Config::botondevolver . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";
		 }

		 $txtdetallecampos.="              <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=consulta&valorclave=" . $arreglodeentidades->[$tindice]{$nombrecampoclave} . "\"><img src=\"" . $Seg::Config::botonconsultar . "\" height=\"25\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		 $txtdetallecampos.="              <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=modificacion&valorclave=" . $arreglodeentidades->[$tindice]{$nombrecampoclave} . "\"><img src=\"" . $Seg::Config::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";
		if (!$permisos->tienepermiso('baja'))
		##{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
			{$txtdetallecampos.=" <td><img src=\"" . $Seg::Config::botoneliminarinhab . "\" height=\"25\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		 else	
			{$txtdetallecampos.="              <td><a href=\"javascript:eliminaentidad('" . $object->getproperty('desctabla') . "','" . $arreglodeentidades->[$tindice]{$nombrecampodescripcion} . "','" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=baja&valorclave=" . $arreglodeentidades->[$tindice]{$nombrecampoclave} . "');\"><img src=\"" . $Seg::Config::botoneliminar . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		 $txtdetallecampos.="            </tr>\n";
		 $txtdetallecampos.="          	</table>\n";		 
		 
		 $txtdetallecampos.="        </div></td>\n";
		 $txtdetallecampos.="        </tr>\n";
		 $txtdetallecampos.=" </table>\n";
	}

		
    	return $txtdetallecampos;
}


########### HASTA ACA LLEGUE!!!!!!!!!!!!!!!!!!!1

sub muestroentidad{
	my $object = shift;
	my $valorclaveamostrar = shift;

	$object->asignovaloresentidad($valorclaveamostrar, "consulta");
	
	my $campoclave=$object->getproperty('campoclave');
	
	if ($campoclave->getproperty('valor') eq "")
		{
			my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
		
			$mensaje->setusuario($object->getproperty('USUARIO'));
			$mensaje->settitulo('No hay campo Clave');
			$mensaje->setcuerpo("La Entidad recibida no posee campo clave (" . $object->getproperty('id') . " - $valorclaveamostrar)<br>Por favor, contáctese con el administrador del sistema");
			$mensaje->mostrar();
		
			exit 0;			
		}	

	my $templateform = Std::Template->new();	
	$templateform->setruta($Seg::Config::formabmgenerico);
	$templateform->setheaderhtml(0);
	
	my $pantallaform;
	
	$pantallaform->{'action_form'} = 'javascript:window.history.back()';
	$pantallaform->{'mensaje_error'}  = '';
	$pantallaform->{'id'} 	= $object->getproperty('id');

    if($object->espopupview())
		{$pantallaform->{'texto_boton'} 	= $object->armoboton("Cerrar", 'CLOSE');}
	else
		{$pantallaform->{'texto_boton'} 	= $object->armoboton("Volver", 'BACK');}
    
	($pantallaform->{'detalle_campos'}, $pantallaform->{'validaciones'}) 	= $object->preparodetallecampos('consulta');

	$templateform->setcampos($pantallaform);
	
	$object->muestropantallabase($templateform->parsear(), $object->armobotonera("FULL"));
}

sub armobotonera {
	my $object = shift;
	my $botoneraparam = shift;

	my $txtbotonera="";

    if($object->espopupview()) {
		return $txtbotonera;
	}

	my $campoclave=$object->getproperty('campoclave');
	my $campodescripcion=$object->getproperty('campodescripcion');
	
	# Pido los permisos para mostrar los botones grisados o no
	my $permisos = $object->getproperty('PERMISOS');

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	 if($object->espopup()) {
			$txtbotonera.="  <td><a href=\"javascript:SeleccionoDelHelp('" . $campoclave->getproperty('valor') . "','" . $campodescripcion->getproperty('valor') . "');\"><img src=\"" . $Seg::Config::botondevolvergde . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";
		 }
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Configbotoneditargdeinhab. "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=modificacion&valorclave=" . $campoclave->getproperty('valor') . "\"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getproperty('desctabla') . "','" . $campodescripcion->getproperty('valor') . "','" . "$cgiaux?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . '&action=baja&valorclave=' . $campoclave->getproperty('valor') . "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=preconsulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";

	 	 if($object->espopup()) {
			$txtbotonera.="  <td><img src=\"" . $Seg::Config::botondevolvergdeinhab . "\" width=\"100\" border=\"0\" alt=\"Seleccionar y Devolver\"></td>\n";
		 }

		$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiabmgen . "?entidad=" . $object->getproperty('id') . "&tipo=" . $object->getproperty('TIPO') . "&action=preconsulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}

sub muestropantallabase {
	my $object = shift;
	my $txt_detalle = shift;
	my $txt_botonera = shift;
	

	my $templateform = Std::Template->new();	
	$templateform->setruta($Seg::Config::baseabmgenerico);
	$templateform->setheaderhtml(0);
	
	my $pantallaform;

	$pantallaform->{'detalle_template'}  = $txt_detalle;
	$pantallaform->{'botonera'} 	= $txt_botonera;

	$templateform->setcampos($pantallaform);
	
	my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
	
 	if(($object->espopup()) || ($object->espopupview())) {

		$mensaje->settemplate($Std::Config::templatehelppopup);
	}

	$mensaje->setusuario($object->getproperty('USUARIO'));
	$mensaje->settitulo("ABM de " . $object->getproperty('desctabla'));
	$mensaje->setcuerpo($templateform->parsear());
	$mensaje->mostrar();

	exit 1;
}

sub asignovaloresentidad {
	my $object = shift;
	my $valorcampoatraer = shift;
	my $accion	= shift;

	my $campoclave=$object->getproperty('campoclave');
	my $queryaux;
	my $listacampos="";

   	for (my $tindice=0; $tindice<$object->getproperty('cantcampos'); $tindice++)
	{
		my $indiceaux = $tindice+1;		
		my $campoactual=$object->getproperty($indiceaux);
	
		 if ($campoactual->esfecha())
			{
			 my $aux_fecha = Std::Fecha->new();
			 $listacampos.=$aux_fecha->getSqlServerSelect($campoactual->getproperty('campo'), $campoactual->getproperty('campo'));
			}
		 else
		 	{$listacampos.=$campoactual->getproperty('campo');}

		 if ($indiceaux!= $object->getproperty('cantcampos'))
		 	{$listacampos.=", "}
	}
	
	if ($campoclave->esnumerico())
		{$queryaux = "SELECT " . $listacampos . " FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "=" . $valorcampoatraer;}
	elsif ($campoclave->esfecha())
		{
			 my $fecha = Std::Fecha->new($valorcampoatraer);			
			 $queryaux = "SELECT " . $listacampos . " FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha('DB') . "'";
			 ## Modifica MMQ $queryaux = "SELECT " . $listacampos . " FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha() . "'";
		}
   	else
		{$queryaux = "SELECT " . $listacampos . " FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $valorcampoatraer . "'";}

	my $query = Std::Query->new($object->getproperty('CONEXION'));
      $Std::Config::debugging_digikol->ShowOnDebug('traigo lista de campos  ' . $queryaux .  " <br>");
	$query->queryrecord($queryaux);		
	
	my $valores = $query->getdatos();		

   	for (my $tindice=0; $tindice<$object->getproperty('cantcampos'); $tindice++)
	{
		my $indiceaux = $tindice+1;
		
		my $campoactual=$object->getproperty($indiceaux);

		my $nombrecampoactual=$campoactual->getproperty('campo');

	    if ($campoactual->espassword())
	  	 {
	  	   $campoactual->setproperty('valor', $valores->{$nombrecampoactual});
	  	 }
	    elsif (($campoactual->esmemo()) && ($accion eq "modificacion"))
	  	 {
	  	 	my $cadena=$valores->{$nombrecampoactual};
	  	 	$cadena=~ s/<br>/\n/ig;
	  	 	
	  	 	$campoactual->setproperty('valor', $cadena);
	  	 	
	  	 }
	    else
	  	 {$campoactual->setproperty('valor', $valores->{$nombrecampoactual});}

			
	}

	return 1;
}

sub traigodescripcion {
	my $object = shift;
	my $valorcampoatraer = shift;

	my $campoclave=$object->getproperty('campoclave');
	my $campodescripcion=$object->getproperty('campodescripcion');
	my $queryaux;
	
	if ($campoclave->esnumerico())
		{$queryaux = "SELECT * FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "=" . $valorcampoatraer;}
	elsif ($campoclave->esfecha())
		{
			 my $fecha = Std::Fecha->new($valorcampoatraer);			
			 $queryaux = "SELECT * FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha('DB') . "'";
			 ## Modifica MMQ -- $queryaux = "SELECT * FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $fecha->getFecha() . "'";
		}
   	else
		{$queryaux = "SELECT * FROM " . $object->{'tabla'} . " WHERE " . $campoclave->getproperty('campo') . "='" . $valorcampoatraer . "'";}

	my $query = Std::Query->new($object->getproperty('CONEXION'));
	$query->queryrecord($queryaux);		
	
	my $valores = $query->getdatos();		

	my $campoauxiliar=$campodescripcion->getproperty('campo');
	return $valores->{$campoauxiliar};
}

sub armoboton {
	my $object = shift;
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

1;
